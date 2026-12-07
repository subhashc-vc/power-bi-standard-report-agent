#!/usr/bin/env python3
"""Validate a PBIR report definition against the enterprise report standards.

Usage:
  python scripts/validate-report.py <.pbip | .Report folder | folder with definition/> [options]

Exit codes: 0 = no FAIL, 1 = at least one FAIL, 2 = usage or input error.
"""
from __future__ import annotations

import argparse
import json
import re
import shutil
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from _common import (  # noqa: E402
    FAIL, NOT_APPLICABLE, NOT_VERIFIED, PASS, WARNING, Config, Exceptions, ResultSet, compute_score,
    contrast_ratio, load_json, results_to_markdown, write_outputs,
)

MISSING = object()
HEX = re.compile(r"^#[0-9A-Fa-f]{6}$")

# (scope, object) -> (gate property, mode). "explicit" needs show == true; "notfalse" only skips an explicit false.
GATES = {
    ("visualContainerObjects", "title"): ("show", "notfalse"),
    ("visualContainerObjects", "subTitle"): ("show", "explicit"),
    ("objects", "labels"): ("show", "explicit"),
    ("objects", "legend"): ("show", "notfalse"),
    ("objects", "header"): ("show", "notfalse"),
    ("objects", "referenceLabelValue"): ("show", "explicit"),
    ("objects", "referenceLabelTitle"): ("show", "explicit"),
    ("objects", "referenceLabelDetail"): ("show", "explicit"),
}
PROPERTY_GATES = {
    ("categoryAxis", "titleFontSize"): ("showAxisTitle", "explicit"),
    ("valueAxis", "titleFontSize"): ("showAxisTitle", "explicit"),
    ("categoryAxis", "fontSize"): ("show", "notfalse"),
    ("valueAxis", "fontSize"): ("show", "notfalse"),
}


# ----------------------------------------------------------------------------------------------
# PBIR value decoding
# ----------------------------------------------------------------------------------------------
def decode_literal(text):
    if not isinstance(text, str):
        return text
    if text in ("true", "false"):
        return text == "true"
    if text == "null":
        return None
    if len(text) >= 2 and text[0] == "'" and text[-1] == "'":
        return text[1:-1].replace("''", "'")
    match = re.fullmatch(r"(-?\d+(?:\.\d+)?)[DLM]?", text)
    if match:
        number = float(match.group(1))
        return int(number) if number.is_integer() else number
    return text


def decode_pbir(value):
    """Decode a PBIR property value to a plain Python value or the string 'ThemeColor'."""
    if isinstance(value, dict):
        if "expr" in value:
            expr = value["expr"]
            if "Literal" in expr:
                return decode_literal(expr["Literal"].get("Value"))
            if "ThemeDataColor" in expr:
                return "ThemeColor"
            return MISSING
        if "solid" in value:
            return decode_pbir(value["solid"].get("color"))
    return MISSING


def decode_theme(value):
    if isinstance(value, dict) and "solid" in value:
        return decode_theme(value["solid"].get("color"))
    return value


def static_entry(entries):
    """Pick the object instance without a metadata selector."""
    if not isinstance(entries, list):
        return None
    fallback = None
    for entry in entries:
        selector = entry.get("selector")
        if selector is None or selector.get("id") == "default":
            return entry.get("properties", {})
        if fallback is None and "metadata" not in selector:
            fallback = entry.get("properties", {})
    return fallback


def norm_color(value):
    return value.upper() if isinstance(value, str) and HEX.match(value) else value


# ----------------------------------------------------------------------------------------------
# Report loading
# ----------------------------------------------------------------------------------------------
class Report:
    def __init__(self, path: Path):
        self.root = self._resolve(path)
        self.definition = self.root / "definition"
        if not self.definition.is_dir():
            raise ValueError(f"No PBIR 'definition' folder found in {self.root}. PBIR-Legacy (report.json at the report root) is not supported.")
        self.report_json = load_json(self.definition / "report.json") if (self.definition / "report.json").exists() else {}
        pages_meta = self.definition / "pages" / "pages.json"
        self.page_order = load_json(pages_meta).get("pageOrder", []) if pages_meta.exists() else []
        self.pages = []
        pages_dir = self.definition / "pages"
        names = list(self.page_order)
        if pages_dir.is_dir():
            names += sorted(p.name for p in pages_dir.iterdir() if p.is_dir() and p.name not in names)
        for name in names:
            page_file = pages_dir / name / "page.json"
            if not page_file.exists():
                continue
            page = {"id": name, "file": page_file, "json": load_json(page_file), "visuals": []}
            visuals_dir = pages_dir / name / "visuals"
            if visuals_dir.is_dir():
                for vdir in sorted(p for p in visuals_dir.iterdir() if p.is_dir()):
                    vfile = vdir / "visual.json"
                    if vfile.exists():
                        page["visuals"].append({"id": vdir.name, "file": vfile, "json": load_json(vfile)})
            self.pages.append(page)
        self.theme = self._load_custom_theme()

    @staticmethod
    def _resolve(path: Path) -> Path:
        path = Path(path)
        if path.suffix.lower() == ".pbip":
            sibling = path.with_name(path.stem + ".Report")
            if sibling.is_dir():
                return sibling
            raise ValueError(f"Cannot find {sibling} next to {path}")
        if (path / "definition").is_dir():
            return path
        if path.name == "definition" and path.is_dir():
            return path.parent
        candidates = [p for p in path.glob("*.Report") if p.is_dir()] if path.is_dir() else []
        if len(candidates) == 1:
            return candidates[0]
        if len(candidates) > 1:
            raise ValueError("Multiple .Report folders found; pass the one to validate.")
        return path

    def _load_custom_theme(self):
        custom = (self.report_json.get("themeCollection") or {}).get("customTheme")
        if not custom:
            return None
        name = custom.get("name")
        file = self.root / "StaticResources" / "RegisteredResources" / (name or "")
        if name and file.exists():
            return {"name": name, "file": file, "json": load_json(file)}
        return {"name": name, "file": file, "json": None}

    def theme_lookup(self, vtype, obj, prop):
        theme = self.theme["json"] if self.theme else None
        if not theme:
            return MISSING
        styles = theme.get("visualStyles", {})
        for level in (vtype, "*"):
            entries = (styles.get(level, {}).get("*", {}) or {}).get(obj)
            if entries:
                entry = next((e for e in entries if "$id" not in e), entries[0])
                if prop in entry:
                    return decode_theme(entry[prop])
        return MISSING


# ----------------------------------------------------------------------------------------------
# Visual helpers
# ----------------------------------------------------------------------------------------------
def visual_info(page, vis, cfg):
    data = vis["json"]
    is_group = "visualGroup" in data
    vtype = "visualGroup" if is_group else data.get("visual", {}).get("visualType", "unknown")
    pos = data.get("position", {})
    title = ""
    vco = data.get("visual", {}).get("visualContainerObjects", {})
    props = static_entry(vco.get("title")) or {}
    text = decode_pbir(props.get("text", {})) if props else MISSING
    if text not in (MISSING, None, ""):
        title = f" '{text}'"
    return {
        "id": vis["id"], "type": vtype, "label": f"{vtype}{title} ({vis['id']})", "file": vis["file"],
        "x": float(pos.get("x", 0)), "y": float(pos.get("y", 0)), "w": float(pos.get("width", 0)),
        "h": float(pos.get("height", 0)), "z": pos.get("z"), "tab": pos.get("tabOrder"),
        "hidden": bool(data.get("isHidden", False)), "group": data.get("parentGroupName"),
        "is_group": is_group, "json": data,
    }


def visual_value(report: Report, info, scope, obj, prop):
    """Return (value, source) where source is 'visual' or 'theme'; value MISSING if unresolved."""
    visual = info["json"].get("visual", {})
    sections = [visual.get(scope, {})]
    if scope == "visualContainerObjects":
        sections.append(visual.get("objects", {}))
    for section in sections:
        props = static_entry(section.get(obj))
        if props and prop in props:
            value = decode_pbir(props[prop])
            if value is not MISSING:
                return value, "visual"
    value = report.theme_lookup(info["type"], obj, prop)
    if value is not MISSING:
        return value, "theme"
    return MISSING, None


def resolve_group(cfg: Config, name):
    groups = cfg.visuals["groups"]
    return groups.get(name, []) if isinstance(name, str) else name


# ----------------------------------------------------------------------------------------------
# Checks
# ----------------------------------------------------------------------------------------------
def is_tooltip(page):
    data = page["json"]
    return data.get("type") == "Tooltip" or (data.get("pageBinding") or {}).get("type") == "Tooltip"


def check_pages(report, cfg, rs):
    canvas = cfg.tokens["canvas"]
    for page in report.pages:
        name = page["json"].get("displayName", page["id"])
        data = page["json"]
        file = page["file"]
        if is_tooltip(page):
            limit = canvas["specialPurposePages"]["tooltip"]
            ok = data.get("width", 0) <= limit["maxWidth"] and data.get("height", 0) <= limit["maxHeight"]
            rs.add("PG-001", PASS if ok else FAIL, "major", page=name, obj="page", prop="width x height",
                   expected=f"<= {limit['maxWidth']} x {limit['maxHeight']} (tooltip page)",
                   actual=f"{data.get('width')} x {data.get('height')}", file=file,
                   correction="Keep tooltip pages within the approved tooltip size.")
            continue
        for check, prop, expected in (("PG-001", "width", canvas["width"]), ("PG-002", "height", canvas["height"])):
            actual = data.get(prop)
            rs.add(check, PASS if actual == expected else FAIL, "critical", page=name, obj="page", prop=prop,
                   expected=expected, actual=actual, file=file,
                   correction=f"Set the page {prop} to {expected} (Custom page size).")
        option = data.get("displayOption")
        rs.add("PG-003", PASS if option == canvas["pbirDisplayOption"] else WARNING, "minor", page=name, obj="page",
               prop="displayOption", expected=canvas["pbirDisplayOption"], actual=option, file=file,
               correction="Set Page view to Fit to page so the canvas scales on laptop screens.")
        bg = static_entry((data.get("objects") or {}).get("background"))
        expected_bg = cfg.tokens["surfaces"]["pageBackground"]
        value = decode_pbir(bg["color"]) if bg and "color" in bg else MISSING
        source = "page"
        if value is MISSING:
            value = report.theme_lookup("page", "background", "color")
            source = "theme"
        if value is MISSING or value == "ThemeColor":
            rs.add("PG-004", NOT_VERIFIED, "minor", page=name, obj="page", prop="background.color",
                   expected=expected_bg, actual="inherited or theme color", file=file,
                   note="Page background is not set explicitly and cannot be resolved from the registered theme.",
                   correction="Register the enterprise theme or set the page background explicitly.")
        else:
            ok = norm_color(value) == expected_bg
            rs.add("PG-004", PASS if ok else FAIL, "minor", page=name, obj="page", prop="background.color",
                   expected=expected_bg, actual=value, file=file, note=f"Resolved from {source}.",
                   correction=f"Set the page background to {expected_bg}.")


def overlap(a, b, tol=0.5):
    return min(a["x"] + a["w"], b["x"] + b["w"]) - max(a["x"], b["x"]) > tol and \
        min(a["y"] + a["h"], b["y"] + b["h"]) - max(a["y"], b["y"]) > tol


def column_edges(cfg):
    layout = cfg.tokens["layout"]
    col = layout["derived"]["columnWidth"]
    gap = layout["horizontalSpacing"]
    left = layout["outerMargin"]
    starts = [left + i * (col + gap) for i in range(layout["gridColumns"])]
    ends = [s + col for s in starts]
    return starts, ends


def check_geometry(report, cfg, rs, page, infos):
    layout = cfg.tokens["layout"]
    canvas = cfg.tokens["canvas"]
    zones = layout["zones"]
    tol = layout["gridSnapTolerance"]
    spacing_tol = layout["spacingTolerance"]
    gap = layout["horizontalSpacing"]
    chrome = set(cfg.visuals["groups"]["chromeVisuals"])
    overlap_ok = set(cfg.visuals["groups"]["overlapAllowedTypes"])
    name = page["json"].get("displayName", page["id"])
    tooltip = is_tooltip(page)
    width = page["json"].get("width", canvas["width"])
    height = page["json"].get("height", canvas["height"])
    left, right = layout["derived"]["contentLeft"], layout["derived"]["contentRight"]
    starts, ends = column_edges(cfg)

    top_level = [i for i in infos if not i["group"] and not i["hidden"]]
    for info in infos:
        if info["group"]:
            rs.add("VZ-001", NOT_VERIFIED, "critical", page=name, obj=info["label"], prop="position",
                   expected="inside canvas", actual="grouped child",
                   note="Child coordinates inside a visual group are not verified by this script.", file=info["file"],
                   correction="Verify grouped visuals manually or ungroup for validation.")
    for info in top_level:
        inside = info["x"] >= -tol and info["y"] >= -tol and info["x"] + info["w"] <= width + tol and \
            info["y"] + info["h"] <= height + tol
        rs.add("VZ-001", PASS if inside else FAIL, "critical", page=name, obj=info["label"], prop="position/size",
               expected=f"inside {width} x {height}",
               actual=f"x={info['x']}, y={info['y']}, w={info['w']}, h={info['h']}", file=info["file"],
               correction="Move or resize the visual so it stays fully inside the page.")
        if tooltip:
            continue
        in_header = info["type"] in chrome and info["y"] + info["h"] <= zones["header"]["height"] + tol
        in_footer = info["type"] in chrome and info["y"] >= zones["footer"]["y"] - tol
        if in_header or in_footer:
            rs.add("VZ-002", PASS, "major", page=name, obj=info["label"], prop="zone",
                   expected="header/footer chrome", actual="header" if in_header else "footer", file=info["file"])
        else:
            top_limit = zones["slicerBand"]["y"]
            bottom_limit = layout["derived"]["contentBottom"]
            ok = info["x"] >= left - tol and info["x"] + info["w"] <= right + tol and \
                info["y"] >= top_limit - tol and info["y"] + info["h"] <= bottom_limit + tol
            rs.add("VZ-002", PASS if ok else FAIL, "major", page=name, obj=info["label"], prop="margins/zones",
                   expected=f"x {left}-{right}, y {top_limit}-{bottom_limit}",
                   actual=f"x={info['x']}-{info['x'] + info['w']}, y={info['y']}-{info['y'] + info['h']}",
                   file=info["file"], correction="Keep content inside the 24 px margins and between the header and footer zones.")

    # Overlaps
    for i, a in enumerate(top_level):
        for b in top_level[i + 1:]:
            if overlap(a, b):
                if a["type"] in overlap_ok or b["type"] in overlap_ok:
                    rs.add("VZ-003", PASS, "major", page=name, obj=f"{a['label']} / {b['label']}", prop="overlap",
                           expected="no overlap unless layered chrome", actual="layered chrome overlap",
                           file=a["file"], note="Overlap allowed because one visual is a shape, image or text box.")
                else:
                    rs.add("VZ-003", FAIL, "major", page=name, obj=f"{a['label']} / {b['label']}", prop="overlap",
                           expected="no overlap", actual="visuals overlap", file=a["file"],
                           correction="Separate the visuals by the standard 16 px spacing or document an approved exception.")
    if not any(overlap(a, b) for i, a in enumerate(top_level) for b in top_level[i + 1:]):
        rs.add("VZ-003", PASS, "major", page=name, obj="page", prop="overlap", expected="no overlap",
               actual="no overlaps", file=page["file"])
    if tooltip:
        return

    layout_infos = [i for i in top_level if not (i["type"] in chrome and (
        i["y"] + i["h"] <= zones["header"]["height"] + tol or i["y"] >= zones["footer"]["y"] - tol))]
    # Grid alignment (data visuals only)
    for info in layout_infos:
        if info["type"] in chrome or info["type"] in cfg.visuals["groups"]["slicers"]:
            continue
        left_ok = any(abs(info["x"] - s) <= tol for s in starts)
        right_ok = any(abs(info["x"] + info["w"] - e) <= tol for e in ends)
        rs.add("VZ-004", PASS if left_ok or right_ok else WARNING, "minor", page=name, obj=info["label"],
               prop="grid alignment", expected="left edge on a column start or right edge on a column end",
               actual=f"x={info['x']}, right={round(info['x'] + info['w'], 2)}", file=info["file"],
               correction="Snap the visual to the 12-column grid (see standards/01-page-layout.md).")

    # Spacing to nearest neighbor (right and below)
    for a in layout_infos:
        if a["type"] in overlap_ok:
            continue
        right_gaps = [b["x"] - (a["x"] + a["w"]) for b in layout_infos
                      if b is not a and b["type"] not in overlap_ok and b["x"] >= a["x"] + a["w"] - tol and
                      min(a["y"] + a["h"], b["y"] + b["h"]) - max(a["y"], b["y"]) > tol]
        below_gaps = [b["y"] - (a["y"] + a["h"]) for b in layout_infos
                      if b is not a and b["type"] not in overlap_ok and b["y"] >= a["y"] + a["h"] - tol and
                      min(a["x"] + a["w"], b["x"] + b["w"]) - max(a["x"], b["x"]) > tol]
        for direction, gaps in (("horizontal", right_gaps), ("vertical", below_gaps)):
            if not gaps:
                continue
            nearest = min(gaps)
            if abs(nearest - gap) <= spacing_tol:
                status = PASS
            elif nearest < gap:
                status = FAIL
            else:
                status = WARNING
            rs.add("VZ-005", status, "major" if status == FAIL else "minor", page=name, obj=a["label"],
                   prop=f"{direction} spacing", expected=gap, actual=round(nearest, 2), file=a["file"],
                   correction="Use exactly 16 px between neighboring visuals.")

    # Minimum size
    minimums = {}
    for entry in cfg.visuals["visualTypes"].values():
        for pbir in entry["pbir"]:
            current = minimums.get(pbir)
            minimums[pbir] = [min(current[0], entry["min"][0]), min(current[1], entry["min"][1])] if current else list(entry["min"])
    for info in top_level:
        if info["type"] not in minimums:
            rs.add("VZ-006", NOT_VERIFIED, "minor", page=name, obj=info["label"], prop="size",
                   expected="minimum from visual-standards.json", actual=f"{info['w']} x {info['h']}",
                   file=info["file"], note="No minimum size is defined for this visual type.")
            continue
        mw, mh = minimums[info["type"]]
        ok = info["w"] >= mw - tol and info["h"] >= mh - tol
        rs.add("VZ-006", PASS if ok else FAIL, "major", page=name, obj=info["label"], prop="size",
               expected=f">= {mw} x {mh}", actual=f"{info['w']} x {info['h']}", file=info["file"],
               correction="Increase the visual size to at least the minimum for its type.")

    # Card row equal height
    cards = [i for i in top_level if i["type"] in cfg.visuals["groups"]["cards"]]
    rows = {}
    for card in cards:
        key = next((k for k in rows if abs(k - card["y"]) <= tol), None)
        rows.setdefault(key if key is not None else card["y"], []).append(card)
    for y, row in rows.items():
        heights = {round(c["h"], 1) for c in row}
        if len(row) > 1:
            rs.add("VZ-007", PASS if len(heights) == 1 else FAIL, "major", page=name, obj=f"card row y={y}",
                   prop="height", expected="equal heights", actual=sorted(heights), file=row[0]["file"],
                   correction="Give every card in the same row the same height (default 144).")

    # Slicer size in the slicer band
    band = zones["slicerBand"]
    sizes = cfg.visuals["sizeVariants"]["slicer"]
    allowed_widths = {sizes[k]["width"] for k in ("small", "medium", "large", "dateRange")}
    for info in top_level:
        if info["type"] == "slicer" and abs(info["y"] - band["y"]) <= tol:
            ok = abs(info["h"] - band["height"]) <= tol and any(abs(info["w"] - w) <= tol for w in allowed_widths)
            rs.add("VZ-008", PASS if ok else WARNING, "minor", page=name, obj=info["label"], prop="size",
                   expected=f"width in {sorted(allowed_widths)}, height {band['height']}",
                   actual=f"{info['w']} x {info['h']}", file=info["file"],
                   correction="Use a standard slicer size (small 220, medium 300, large 360, date range 400 by 80).")


def evaluate_rule(cfg, rule, value):
    kind = rule["kind"]
    ref = (lambda key: cfg.ref(rule[key])) if True else None
    if kind == "fontSize":
        expected = cfg.ref(rule["expectedRef"])
        return abs(float(value) - expected) < 0.01, expected
    if kind == "fontSizeRange":
        lo, hi = cfg.ref(rule["minRef"]), cfg.ref(rule["maxRef"])
        return lo <= float(value) <= hi, f"{lo}-{hi} (default {cfg.ref(rule['defaultRef'])})"
    if kind == "fontFamily":
        allowed = cfg.ref(rule["expectedRef"])
        return str(value).strip("'") in allowed, allowed
    if kind == "number":
        expected = rule["expected"] if "expected" in rule else cfg.ref(rule["expectedRef"])
        return abs(float(value) - float(expected)) < 0.01, expected
    if kind == "bool":
        return bool(value) == rule["expected"], rule["expected"]
    if kind == "color":
        expected = cfg.ref(rule["expectedRef"])
        return norm_color(value) == expected.upper(), expected
    if kind == "enumIn":
        return value in rule["expectedList"], rule["expectedList"]
    raise ValueError(f"Unknown rule kind {kind}")


def check_visual_rules(report, cfg, rs, page, infos):
    name = page["json"].get("displayName", page["id"])
    for info in infos:
        if info["is_group"]:
            continue
        for rule in cfg.visuals["formattingRules"]:
            applies = resolve_group(cfg, rule["appliesTo"])
            if info["type"] not in applies:
                continue
            scope, obj, prop = rule["scope"], rule["object"], rule["property"]
            common = dict(page=name, obj=info["label"], prop=f"{obj}.{prop}", file=info["file"])
            gate = PROPERTY_GATES.get((obj, prop)) or GATES.get((scope, obj))
            if gate:
                gate_value, _ = visual_value(report, info, scope, obj, gate[0])
                skip = (gate[1] == "explicit" and gate_value is not True) or \
                    (gate[1] == "notfalse" and gate_value is False)
                if skip:
                    rs.add(rule["id"], NOT_APPLICABLE, rule["severity"], expected="", actual=f"{gate[0]} not enabled",
                           **common)
                    continue
            value, source = visual_value(report, info, scope, obj, prop)
            if value is MISSING:
                if rule.get("absentMeansPass"):
                    rs.add(rule["id"], PASS, rule["severity"], expected=rule.get("expected"), actual="not set (automatic)",
                           **common)
                else:
                    rs.add(rule["id"], NOT_VERIFIED, rule["severity"], expected=_expected_text(cfg, rule),
                           actual="not set on the visual or in the registered custom theme",
                           note="Value inherits from the base theme or Power BI defaults and cannot be verified from files.",
                           correction=f"Set {obj}.{prop} on the visual or in the enterprise theme.", **common)
                continue
            if value == "ThemeColor":
                rs.add(rule["id"], NOT_VERIFIED, rule["severity"], expected=_expected_text(cfg, rule),
                       actual="theme color reference", note="ThemeDataColor references are not resolved.", **common)
                continue
            ok, expected = evaluate_rule(cfg, rule, value)
            status = PASS if ok else (FAIL if rule["tier"] == "mandatory" else WARNING)
            rs.add(rule["id"], status, rule["severity"], expected=expected, actual=value,
                   note=f"Resolved from {source}." if source == "theme" else "",
                   correction=f"Set {obj}.{prop} to the standard value ({rule['description']})", **common)


def _expected_text(cfg, rule):
    try:
        return evaluate_rule(cfg, rule, 0 if rule["kind"] not in ("color", "fontFamily", "enumIn") else "")[1]
    except Exception:
        return rule.get("expected", "")


def collect_literals(node, hits, path=""):
    if isinstance(node, dict):
        if "Literal" in node and isinstance(node["Literal"], dict):
            val = decode_literal(node["Literal"].get("Value"))
            if isinstance(val, str) and HEX.match(val):
                hits.append((path, val))
        for key, child in node.items():
            collect_literals(child, hits, f"{path}/{key}")
    elif isinstance(node, list):
        for i, child in enumerate(node):
            collect_literals(child, hits, f"{path}/{i}")


def literal_property_name(path: str) -> str:
    """Name of the formatting property that owns a literal found at `path` by collect_literals."""
    parts = [p for p in path.split("/") if p]
    while parts and parts[-1] in ("expr", "Literal"):
        parts.pop()
    if len(parts) >= 2 and parts[-1] == "color" and parts[-2] == "solid":
        parts = parts[:-2]
    return parts[-1] if parts else ""


def check_colors_and_access(report, cfg, rs, page, infos):
    name = page["json"].get("displayName", page["id"])
    approved = cfg.approved_colors()
    acc = cfg.tokens["accessibility"]
    chrome = set(cfg.visuals["groups"]["decorativeAllowedWithoutTitle"])
    data_types = set(cfg.visuals["groups"]["dataVisuals"])
    for info in infos:
        if info["is_group"]:
            continue
        visual = info["json"].get("visual", {})
        hits = []
        collect_literals(visual, hits)
        off = sorted({val.upper() for _, val in hits if val.upper() not in approved})
        rs.add("CL-001", PASS if not off else FAIL, "major", page=name, obj=info["label"], prop="colors",
               expected="colors from the approved palette", actual=off or "all approved", file=info["file"],
               correction="Replace unapproved colors with palette colors or a theme color.")
        # Contrast
        bg_value, _ = visual_value(report, info, "visualContainerObjects", "background", "color")
        background = norm_color(bg_value) if isinstance(bg_value, str) and HEX.match(bg_value) else cfg.tokens["surfaces"]["visualBackground"]
        low = []
        text_props = []
        for path, val in hits:
            prop_name = literal_property_name(path)
            is_text = bool(re.search(r"(fontColor|labelColor|titleColor|FontColor)$", prop_name)) or (
                prop_name == "color" and re.search(r"/(labels|calloutValue|target)/", path) is not None)
            if not is_text:
                continue
            text_props.append((path, val))
            ratio = contrast_ratio(val, background)
            if ratio < acc["minimumTextContrastRatio"]:
                low.append(f"{val} on {background} = {ratio:.2f}")
            rs.add("CL-002", PASS if not low else FAIL, "major", page=name, obj=info["label"], prop="text contrast",
                   expected=f">= {acc['minimumTextContrastRatio']}:1", actual=low or "meets minimum", file=info["file"],
                   correction="Use a darker text color. Text must meet 4.5:1 contrast on its background.")
        else:
            rs.add("CL-002", NOT_VERIFIED, "major", page=name, obj=info["label"], prop="text contrast",
                   expected=f">= {acc['minimumTextContrastRatio']}:1", actual="no explicit text colors",
                   file=info["file"], note="Text colors inherit from the theme and are not resolved.")
        # Alt text and title
        alt, _ = visual_value(report, info, "visualContainerObjects", "general", "altText")
        needs_alt = info["type"] in data_types or info["type"] == "image"
        if not needs_alt:
            rs.add("AC-001", NOT_APPLICABLE, "major", page=name, obj=info["label"], prop="general.altText",
                   expected="", actual="decorative or chrome visual", file=info["file"])
        else:
            ok = isinstance(alt, str) and alt.strip() != ""
            rs.add("AC-001", PASS if ok else FAIL, "major", page=name, obj=info["label"], prop="general.altText",
                   expected="non-empty alternative text", actual=alt if ok else "missing", file=info["file"],
                   correction="Add meaningful alternative text in Format > General > Alt text.")
        if info["type"] in data_types and info["type"] not in cfg.visuals["groups"]["cards"]:
            show, _ = visual_value(report, info, "visualContainerObjects", "title", "show")
            if show is False:
                rs.add("AC-002", FAIL, "major", page=name, obj=info["label"], prop="title.show", expected=True,
                       actual=False, file=info["file"], correction="Show a meaningful visual title.")
            elif show is True:
                rs.add("AC-002", PASS, "major", page=name, obj=info["label"], prop="title.show", expected=True,
                       actual=True, file=info["file"])
            else:
                rs.add("AC-002", NOT_VERIFIED, "major", page=name, obj=info["label"], prop="title.show",
                       expected=True, actual="not set", file=info["file"],
                       note="Title visibility inherits from the theme or default.")
        else:
            rs.add("AC-002", NOT_APPLICABLE, "major", page=name, obj=info["label"], prop="title.show",
                   expected="", actual="card category label or non-data visual", file=info["file"])


def check_tab_order(cfg, rs, page, infos):
    name = page["json"].get("displayName", page["id"])
    tabbed = [i for i in infos if i["tab"] is not None and not i["hidden"] and not i["group"]]
    if not tabbed:
        rs.add("AC-003", NOT_VERIFIED, "minor", page=name, obj="page", prop="position.tabOrder", expected="unique, reading order",
               actual="no tabOrder values", file=page["file"])
        return
    orders = [i["tab"] for i in tabbed]
    unique = len(set(orders)) == len(orders)
    reading = sorted(tabbed, key=lambda i: (round(i["y"] / 8), i["x"]))
    in_order = [i["tab"] for i in reading] == sorted(orders)
    status = PASS if unique and in_order else (FAIL if not unique else WARNING)
    rs.add("AC-003", status, "minor", page=name, obj="page", prop="position.tabOrder",
           expected="unique values following left-to-right, top-to-bottom reading order",
           actual="unique and ordered" if status == PASS else ("duplicate values" if not unique else "not in reading order"),
           file=page["file"], correction="Renumber tabOrder so keyboard focus follows the reading order.")


def check_performance(cfg, rs, page, infos):
    name = page["json"].get("displayName", page["id"])
    chrome = set(cfg.visuals["groups"]["chromeVisuals"])
    count = sum(1 for i in infos if i["type"] not in chrome and not i["is_group"])
    perf = cfg.tokens["performance"]
    if count > perf["maxVisualsPerPageHard"]:
        status = FAIL
    elif count > perf["maxVisualsPerPageTarget"]:
        status = WARNING
    else:
        status = PASS
    rs.add("PF-001", status, "minor", page=name, obj="page", prop="visual count",
           expected=f"<= {perf['maxVisualsPerPageTarget']} (hard {perf['maxVisualsPerPageHard']})", actual=count,
           file=page["file"], correction="Split the page or remove visuals that do not support a decision.")


def check_theme(report, cfg, rs):
    custom = report.theme
    file = report.definition / "report.json"
    if not custom:
        rs.add("TH-001", FAIL, "major", page="(report)", obj="report", prop="themeCollection.customTheme",
               expected="enterprise theme registered", actual="no custom theme", file=file,
               correction="Register themes/enterprise-powerbi-theme.json as the custom theme.")
        return
    is_enterprise = "enterprise" in (custom["name"] or "").lower()
    rs.add("TH-001", PASS if is_enterprise else FAIL, "major", page="(report)", obj="report",
           prop="themeCollection.customTheme.name", expected="EnterpriseTheme-<guid>.json", actual=custom["name"],
           file=file, correction="Register the enterprise theme (see standards/12-naming-conventions.md).")
    if custom["json"] is None:
        rs.add("TH-002", FAIL, "major", page="(report)", obj="report", prop="theme file", expected="registered file exists",
               actual="file not found", file=custom["file"], correction="Add the theme file to StaticResources/RegisteredResources.")
        return
    colors = custom["json"].get("dataColors", [])
    expected = cfg.tokens["colors"]["categorical"]
    ok = [c.upper() for c in colors[:len(expected)]] == [c.upper() for c in expected]
    rs.add("TH-002", PASS if ok else FAIL, "major", page="(report)", obj="report", prop="theme.dataColors",
           expected=expected, actual=colors, file=custom["file"],
           correction="Re-copy themes/enterprise-powerbi-theme.json and rotate the GUID suffix.")


def locate_cli():
    return shutil.which("powerbi-report-author")


def run_cli(args, timeout=120):
    exe = locate_cli()
    if not exe:
        return None
    try:
        proc = subprocess.run([exe, *args], capture_output=True, text=True, timeout=timeout, encoding="utf-8")
    except (OSError, subprocess.TimeoutExpired):
        return None
    try:
        return proc.returncode, json.loads(proc.stdout.strip() or "{}")
    except json.JSONDecodeError:
        return proc.returncode, None


def check_schema(report, cfg, rs, pages_infos, skip_cli):
    file = report.root
    if skip_cli or not locate_cli():
        reason = "skipped by --skip-cli" if skip_cli else "powerbi-report-author CLI not found on PATH"
        rs.add("SC-001", NOT_VERIFIED, "critical", page="(report)", obj="report", prop="PBIR schema validation",
               expected="powerbi-report-author validate succeeds", actual=reason, file=file,
               correction="Install or enable the powerbi-report-author CLI and re-run.")
        rs.add("SC-002", NOT_VERIFIED, "major", page="(report)", obj="report", prop="supported formatting objects",
               expected="only objects supported by the visual type", actual=reason, file=file)
        return
    outcome = run_cli(["validate", str(report.root)])
    if outcome is None or outcome[1] is None:
        rs.add("SC-001", NOT_VERIFIED, "critical", page="(report)", obj="report", prop="PBIR schema validation",
               expected="powerbi-report-author validate succeeds", actual="CLI returned no parsable output", file=file)
    else:
        data = outcome[1].get("data", {})
        errors = data.get("errorCount", 0)
        ok = data.get("result") == "succeeded" and errors == 0
        detail = "succeeded" if ok else json.dumps(outcome[1])[:300]
        rs.add("SC-001", PASS if ok else FAIL, "critical", page="(report)", obj="report", prop="PBIR schema validation",
               expected="0 errors", actual=detail, file=file, correction="Fix the schema errors reported by powerbi-report-author validate.")
    cache = {}
    for page, infos in pages_infos:
        name = page["json"].get("displayName", page["id"])
        for info in infos:
            if info["is_group"]:
                continue
            vtype = info["type"]
            if vtype not in cache:
                res = run_cli(["formatting", "list-objects", vtype])
                data = (res[1] or {}).get("data") if res else None
                if data and "objects" in data:
                    strip = lambda names: [re.sub(r"\s*\(selector:.*\)$", "", n) for n in names]
                    data = {"objects": strip(data["objects"]),
                            "visualContainerObjects": strip(data.get("visualContainerObjects", []))}
                cache[vtype] = data if data and "objects" in data else None
            known = cache[vtype]
            if known is None:
                rs.add("SC-002", NOT_VERIFIED, "major", page=name, obj=info["label"], prop="objects",
                       expected="supported objects", actual="CLI metadata unavailable for this visual type", file=info["file"])
                continue
            visual = info["json"].get("visual", {})
            unknown = sorted(set(visual.get("objects", {})) - set(known["objects"]) - set(known.get("visualContainerObjects", [])))
            unknown += sorted(f"visualContainerObjects.{k}" for k in set(visual.get("visualContainerObjects", {})) - set(known.get("visualContainerObjects", [])))
            rs.add("SC-002", PASS if not unknown else FAIL, "major", page=name, obj=info["label"], prop="objects",
                   expected="objects supported by the visual type", actual=unknown or "all supported", file=info["file"],
                   correction="Remove or replace formatting objects that the visual type does not support.")


def add_manual_checks(rs, report):
    manual = [
        ("MV-001", "Screen reader behavior and focus order", "Test with a screen reader in Power BI Service."),
        ("MV-002", "Hover and pressed states", "Confirm interaction states in Power BI Desktop."),
        ("MV-003", "Font weight rendering (Semibold, Bold)", "Compare rendering with the typography standard in Desktop."),
        ("MV-004", "Layout at 1920x1080, 1600x900 and 1366x768", "Review each page with Fit to page at each resolution."),
        ("MV-005", "Visual interaction behavior (cross-filter, drill-through, reset)", "Click through every interaction against the business requirements."),
        ("MV-006", "Business correctness of numbers", "Reconcile measures with an approved source."),
    ]
    for check_id, prop, how in manual:
        rs.add(check_id, NOT_VERIFIED, "info", page="(report)", obj="report", prop=prop, expected="confirmed by a person",
               actual="not automatable from files", file=report.root, correction=how)


def run(args) -> int:
    try:
        cfg = Config(args.config_dir)
        report = Report(Path(args.path))
    except (ValueError, OSError, KeyError, json.JSONDecodeError) as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 2
    exceptions = Exceptions(args.exceptions)
    rs = ResultSet(exceptions)
    if not report.pages:
        print("error: no pages found in the report definition.", file=sys.stderr)
        return 2
    pages_infos = []
    for page in report.pages:
        infos = [visual_info(page, v, cfg) for v in page["visuals"]]
        pages_infos.append((page, infos))
        check_pages_single = [page]
    check_pages(report, cfg, rs)
    for page, infos in pages_infos:
        check_geometry(report, cfg, rs, page, infos)
        check_visual_rules(report, cfg, rs, page, infos)
        check_colors_and_access(report, cfg, rs, page, infos)
        check_tab_order(cfg, rs, page, infos)
        check_performance(cfg, rs, page, infos)
    check_theme(report, cfg, rs)
    check_schema(report, cfg, rs, pages_infos, args.skip_cli)
    add_manual_checks(rs, report)

    summary = compute_score(rs.results, cfg.tokens)
    notes = list(exceptions.problems)
    payload = {"tool": "validate-report", "target": str(report.root), "summary": summary, "results": rs.results}
    markdown = results_to_markdown("Report validation results", str(report.root), rs.results, summary, notes)
    write_outputs(args.output_json, args.output_md, payload, markdown)
    counts = summary["counts"]
    print(f"Report validation: score={summary['complianceScorePercent']}% coverage={summary['validationCoveragePercent']}% "
          + " ".join(f"{k}={v}" for k, v in counts.items()))
    for r in rs.results:
        if r["status"] == FAIL:
            print(f"  FAIL {r['checkId']} [{r['page']}] {r['object']} {r['property']}: expected {r['expected']}, actual {r['actual']}")
    return 1 if counts[FAIL] else 0


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description="Validate a PBIR report against the enterprise standards.")
    parser.add_argument("path", help=".pbip file, .Report folder, or folder containing definition/")
    parser.add_argument("--config-dir", default=None, help="Config folder (default: repository config/)")
    parser.add_argument("--exceptions", default=str(Path(__file__).resolve().parents[1] / "config" / "approved-exceptions.json"))
    parser.add_argument("--output-json", default=None)
    parser.add_argument("--output-md", default=None)
    parser.add_argument("--skip-cli", action="store_true", help="Do not call powerbi-report-author (SC-001/SC-002 become NOT VERIFIED)")
    return run(parser.parse_args(argv))


if __name__ == "__main__":
    sys.exit(main())
