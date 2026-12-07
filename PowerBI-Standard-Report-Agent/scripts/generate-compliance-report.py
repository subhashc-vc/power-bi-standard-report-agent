#!/usr/bin/env python3
"""Combine validator result files into one compliance report (Markdown and JSON).

Usage:
  python scripts/generate-compliance-report.py --inputs report-results.json model-results.json --out-dir validation-results [--name <ReportName>]

Exit codes: 0 = thresholds met, 1 = thresholds not met or a critical FAIL exists, 2 = usage or input error.
"""
from __future__ import annotations

import argparse
import datetime as dt
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from _common import (  # noqa: E402
    FAIL, NOT_APPLICABLE, NOT_VERIFIED, PASS, WARNING, Config, compute_score, load_json, md_escape,
)

SEVERITY_ORDER = {"critical": 0, "major": 1, "minor": 2, "info": 3}


def table(rows, headers):
    lines = ["| " + " | ".join(headers) + " |", "|" + "---|" * len(headers)]
    lines += ["| " + " | ".join(md_escape(c) for c in row) + " |" for row in rows]
    return lines


def build(inputs, name, cfg):
    all_results, sources = [], []
    for path in inputs:
        data = load_json(Path(path))
        if "results" not in data:
            raise ValueError(f"{path} is not a validator result file (missing 'results').")
        tool = data.get("tool", Path(path).stem)
        sources.append({"file": str(path), "tool": tool, "target": data.get("target", "")})
        for result in data["results"]:
            result = dict(result)
            result["source"] = tool
            all_results.append(result)
    overall = compute_score(all_results, cfg.tokens)
    per_tool = {}
    for src in sources:
        subset = [r for r in all_results if r["source"] == src["tool"]]
        per_tool[src["tool"]] = compute_score(subset, cfg.tokens)
    return all_results, sources, overall, per_tool


def render_markdown(name, sources, results, overall, per_tool):
    verdict = "MEETS thresholds" if overall["meetsThresholds"] else "DOES NOT MEET thresholds"
    lines = [f"# Compliance report - {name}", "",
             f"- Generated: {dt.datetime.now().isoformat(timespec='seconds')}",
             f"- Verdict: **{verdict}** (score >= {overall['passThresholdPercent']}%, coverage >= "
             f"{overall['minimumCoveragePercent']}%, no critical FAIL)",
             f"- Compliance score (verified, applicable checks only): **{overall['complianceScorePercent']}%**",
             f"- Validation coverage: **{overall['validationCoveragePercent']}%** "
             f"({overall['verifiedChecks']} verified, {overall['notVerifiedChecks']} not verified)",
             "- Status counts: " + ", ".join(f"{k} {v}" for k, v in overall["counts"].items()),
             "", "## Inputs", ""]
    lines += table([[s["tool"], s["target"], s["file"]] for s in sources], ["Validator", "Target", "Result file"])
    lines += ["", "## Score by validator", ""]
    lines += table([[tool, s["complianceScorePercent"], s["validationCoveragePercent"], s["counts"][FAIL], s["counts"][WARNING],
                     s["counts"][NOT_VERIFIED]] for tool, s in per_tool.items()],
                   ["Validator", "Score %", "Coverage %", "FAIL", "WARNING", "NOT VERIFIED"])
    lines += ["", "## Scoring method", "",
              "Score = (weight of PASS + 0.5 x weight of WARNING) / weight of (PASS + FAIL + WARNING). "
              "Severity weights: critical 5, major 3, minor 1, info 0. NOT VERIFIED and NOT APPLICABLE checks are excluded "
              "from the score and reported as coverage instead."]

    def section(title, status, limit=None):
        rows = [r for r in results if r["status"] == status]
        rows.sort(key=lambda r: (SEVERITY_ORDER.get(r["severity"], 9), r["checkId"], r.get("page", ""), r.get("object", "")))
        lines.extend(["", f"## {title} ({len(rows)})", ""])
        if not rows:
            lines.append("None.")
            return
        shown = rows if limit is None else rows[:limit]
        lines.extend(table([[r["checkId"], r["severity"], r.get("page", ""), r.get("object", ""), r.get("property", ""),
                             r.get("expected", ""), r.get("actual", ""), r.get("file", ""), r.get("recommendedCorrection", "")]
                            for r in shown],
                           ["Check", "Severity", "Page", "Object", "Property", "Expected", "Actual", "File", "Correction"]))
        if limit is not None and len(rows) > limit:
            lines.append(f"\n{len(rows) - limit} more in the JSON report.")

    section("Failures", FAIL)
    section("Warnings", WARNING)
    section("Not verified (manual verification or unresolved inheritance)", NOT_VERIFIED)
    exceptions = [r for r in results if r["status"] == NOT_APPLICABLE and r.get("exception")]
    lines += ["", f"## Approved exceptions applied ({len(exceptions)})", ""]
    if exceptions:
        lines += table([[r["checkId"], r.get("page", ""), r.get("object", ""), r.get("originalStatus", ""),
                         r["exception"].get("reason"), r["exception"].get("approvedBy"), r["exception"].get("expires")]
                        for r in exceptions], ["Check", "Page", "Object", "Original status", "Reason", "Approved by", "Expires"])
    else:
        lines.append("None.")
    lines += ["", "## Limits of this report", "",
              "- Results cover only what can be read from PBIR and TMDL files and from the installed `powerbi-report-author` metadata.",
              "- Rendering, interactions, screen reader behavior, business correctness and security were not verified unless listed as PASS.",
              "- A high score with low coverage is not evidence of compliance; review the NOT VERIFIED list."]
    return "\n".join(lines) + "\n"


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description="Generate a combined compliance report from validator result files.")
    parser.add_argument("--inputs", nargs="+", required=True, help="Result JSON files from the validators")
    parser.add_argument("--out-dir", default="validation-results")
    parser.add_argument("--name", default="Power BI report")
    parser.add_argument("--config-dir", default=None)
    args = parser.parse_args(argv)
    try:
        cfg = Config(args.config_dir)
        results, sources, overall, per_tool = build(args.inputs, args.name, cfg)
    except (ValueError, OSError, KeyError, json.JSONDecodeError) as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 2
    out = Path(args.out_dir)
    out.mkdir(parents=True, exist_ok=True)
    payload = {"name": args.name, "generated": dt.datetime.now().isoformat(timespec="seconds"), "sources": sources,
               "summary": overall, "summaryByValidator": per_tool, "results": results}
    (out / "compliance-report.json").write_text(json.dumps(payload, indent=2) + "\n", encoding="utf-8")
    (out / "compliance-report.md").write_text(render_markdown(args.name, sources, results, overall, per_tool), encoding="utf-8")
    print(f"Compliance score={overall['complianceScorePercent']}% coverage={overall['validationCoveragePercent']}% "
          f"meetsThresholds={overall['meetsThresholds']}")
    print(f"Wrote {out / 'compliance-report.md'} and {out / 'compliance-report.json'}")
    return 0 if overall["meetsThresholds"] else 1


if __name__ == "__main__":
    sys.exit(main())
