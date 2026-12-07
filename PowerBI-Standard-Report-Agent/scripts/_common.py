"""Shared helpers for the validation scripts (stdlib only)."""
from __future__ import annotations

import datetime as _dt
import json
import re
from pathlib import Path

PASS = "PASS"
FAIL = "FAIL"
WARNING = "WARNING"
NOT_VERIFIED = "NOT VERIFIED"
NOT_APPLICABLE = "NOT APPLICABLE"
STATUSES = (PASS, FAIL, WARNING, NOT_VERIFIED, NOT_APPLICABLE)


def repo_root() -> Path:
    return Path(__file__).resolve().parents[1]


def load_json(path: Path):
    with open(path, "r", encoding="utf-8-sig") as handle:
        return json.load(handle)


class Config:
    def __init__(self, config_dir: Path | None = None):
        config_dir = Path(config_dir) if config_dir else repo_root() / "config"
        self.dir = config_dir
        self.tokens = load_json(config_dir / "design-tokens.json")
        self.visuals = load_json(config_dir / "visual-standards.json")
        self.formats = load_json(config_dir / "data-format-standards.json")

    def ref(self, dotted: str):
        node = self.tokens
        for part in dotted.split("."):
            node = node[part]
        return node

    def approved_colors(self) -> set[str]:
        colors = self.tokens["colors"]
        found: set[str] = set()

        def walk(node):
            if isinstance(node, str):
                if re.fullmatch(r"#[0-9A-Fa-f]{6}", node):
                    found.add(node.upper())
            elif isinstance(node, list):
                for item in node:
                    walk(item)
            elif isinstance(node, dict):
                for value in node.values():
                    walk(value)

        walk(colors)
        walk(self.tokens["surfaces"])
        return found


class Exceptions:
    """Approved exception records loaded from config/approved-exceptions.json."""

    def __init__(self, path: Path | None = None, today: _dt.date | None = None):
        self.records: list[dict] = []
        self.today = today or _dt.date.today()
        self.problems: list[str] = []
        if path and Path(path).exists():
            data = load_json(Path(path))
            for rec in data.get("exceptions", []):
                missing = [k for k in ("checkId", "reason", "approvedBy", "approvedOn") if not rec.get(k)]
                if missing:
                    self.problems.append(f"Exception record ignored (missing {', '.join(missing)}): {rec}")
                    continue
                self.records.append(rec)

    def match(self, result: dict) -> dict | None:
        for rec in self.records:
            if rec["checkId"] != result["checkId"]:
                continue
            if rec.get("page") not in (None, "*", result.get("page")):
                continue
            wanted = rec.get("object")
            actual_obj = result.get("object", "")
            if wanted not in (None, "*", actual_obj) and not actual_obj.endswith(f"({wanted})"):
                continue
            expires = rec.get("expires")
            if expires:
                try:
                    if _dt.date.fromisoformat(expires) < self.today:
                        continue
                except ValueError:
                    continue
            return rec
        return None


class ResultSet:
    def __init__(self, exceptions: Exceptions | None = None):
        self.results: list[dict] = []
        self.exceptions = exceptions or Exceptions()

    def add(self, check_id, status, severity, *, page="", obj="", prop="", expected="", actual="",
            file="", correction="", note=""):
        result = {
            "checkId": check_id,
            "page": page,
            "object": obj,
            "property": prop,
            "expected": _plain(expected),
            "actual": _plain(actual),
            "status": status,
            "severity": severity,
            "file": str(file),
            "recommendedCorrection": correction,
        }
        if note:
            result["note"] = note
        if status in (FAIL, WARNING):
            rec = self.exceptions.match(result)
            if rec:
                result["originalStatus"] = status
                result["status"] = NOT_APPLICABLE
                result["exception"] = {k: rec.get(k) for k in ("reason", "approvedBy", "approvedOn", "expires")}
        self.results.append(result)
        return result


def _plain(value):
    if isinstance(value, float) and value.is_integer():
        return int(value)
    if isinstance(value, (list, tuple)):
        return [_plain(v) for v in value]
    return value


def compute_score(results: list[dict], tokens: dict) -> dict:
    val = tokens["validation"]
    weights = val["severityWeights"]
    credit = val["warningCredit"]
    earned = possible = 0.0
    counts = {s: 0 for s in STATUSES}
    for r in results:
        counts[r["status"]] += 1
        weight = weights.get(r["severity"], 0)
        if r["status"] == PASS:
            earned += weight
            possible += weight
        elif r["status"] == WARNING:
            earned += weight * credit
            possible += weight
        elif r["status"] == FAIL:
            possible += weight
    verified = counts[PASS] + counts[FAIL] + counts[WARNING]
    denominator = verified + counts[NOT_VERIFIED]
    score = round(earned / possible * 100, 1) if possible else None
    coverage = round(verified / denominator * 100, 1) if denominator else None
    critical_fail = any(r["status"] == FAIL and r["severity"] == "critical" for r in results)
    return {
        "counts": counts,
        "verifiedChecks": verified,
        "notVerifiedChecks": counts[NOT_VERIFIED],
        "complianceScorePercent": score,
        "validationCoveragePercent": coverage,
        "passThresholdPercent": val["passThresholdPercent"],
        "minimumCoveragePercent": val["minimumCoveragePercent"],
        "criticalFailure": critical_fail,
        "meetsThresholds": bool(
            score is not None
            and score >= val["passThresholdPercent"]
            and coverage is not None
            and coverage >= val["minimumCoveragePercent"]
            and not critical_fail
        ),
    }


def md_escape(value) -> str:
    text = "" if value is None else str(value)
    return text.replace("|", "\\|").replace("\n", " ")


def results_to_markdown(title: str, target: str, results: list[dict], summary: dict, extra_notes=None) -> str:
    lines = [f"# {title}", "", f"- Target: `{target}`",
             f"- Generated: {_dt.datetime.now().isoformat(timespec='seconds')}"]
    lines += [
        f"- Compliance score (verified checks only): {summary['complianceScorePercent']}%",
        f"- Validation coverage: {summary['validationCoveragePercent']}%",
        "- Status counts: " + ", ".join(f"{k} {v}" for k, v in summary["counts"].items()),
        "",
    ]
    for note in extra_notes or []:
        lines.append(f"> {note}")
    if extra_notes:
        lines.append("")
    order = {FAIL: 0, WARNING: 1, NOT_VERIFIED: 2, PASS: 3, NOT_APPLICABLE: 4}
    lines += [
        "| Check ID | Page | Object | Property | Expected | Actual | Status | Severity | File | Recommended correction |",
        "|---|---|---|---|---|---|---|---|---|---|",
    ]
    for r in sorted(results, key=lambda x: (order[x["status"]], x["checkId"], x["page"], x["object"])):
        lines.append("| " + " | ".join(md_escape(r.get(k, "")) for k in (
            "checkId", "page", "object", "property", "expected", "actual", "status", "severity", "file",
            "recommendedCorrection")) + " |")
    lines.append("")
    return "\n".join(lines)


def write_outputs(args_json, args_md, payload: dict, markdown: str):
    if args_json:
        path = Path(args_json)
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(json.dumps(payload, indent=2) + "\n", encoding="utf-8")
    if args_md:
        path = Path(args_md)
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(markdown, encoding="utf-8")


def contrast_ratio(fg: str, bg: str) -> float:
    def lum(hex_color: str) -> float:
        hex_color = hex_color.lstrip("#")
        channels = [int(hex_color[i:i + 2], 16) / 255 for i in (0, 2, 4)]
        lin = [c / 12.92 if c <= 0.03928 else ((c + 0.055) / 1.055) ** 2.4 for c in channels]
        return 0.2126 * lin[0] + 0.7152 * lin[1] + 0.0722 * lin[2]

    l1, l2 = lum(fg), lum(bg)
    hi, lo = max(l1, l2), min(l1, l2)
    return (hi + 0.05) / (lo + 0.05)
