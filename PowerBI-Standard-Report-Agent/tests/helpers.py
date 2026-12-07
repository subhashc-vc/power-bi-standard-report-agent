"""Test helpers that build small PBIR report folders (test fixtures, not deliverable reports)."""
from __future__ import annotations

import copy
import json
import shutil
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SCHEMA_BASE = "https://developer.microsoft.com/json-schemas/fabric/item/report/definition"
THEME_FILE = "EnterpriseTheme-a1b2c3d4.json"


def lit(value):
    return {"expr": {"Literal": {"Value": value}}}


def color(hex_value):
    return {"solid": {"color": lit(f"'{hex_value}'")}}


def obj(**props):
    return [{"properties": props}]


def vco_standard(alt="Alternative text for the visual", title=True):
    return {
        "title": obj(show=lit("true" if title else "false"), fontSize=lit("18D"), fontFamily=lit("'Segoe UI Semibold'")),
        "background": obj(color=color("#FFFFFF")),
        "border": obj(color=color("#E2E5E9"), radius=lit("8D"), width=lit("1D")),
        "dropShadow": obj(show=lit("false")),
        "general": obj(altText=lit(f"'{alt}'")),
    }


def measure_field(entity, prop):
    return {"field": {"Measure": {"Expression": {"SourceRef": {"Entity": entity}}, "Property": prop}},
            "queryRef": f"{entity}.{prop}", "nativeQueryRef": prop}


def column_field(entity, prop):
    return {"field": {"Column": {"Expression": {"SourceRef": {"Entity": entity}}, "Property": prop}},
            "queryRef": f"{entity}.{prop}", "nativeQueryRef": prop}


def column_chart(name, x, y, w, h, tab=1000, **overrides):
    objects = {
        "categoryAxis": obj(fontSize=lit("13D"), titleFontSize=lit("14D"), showAxisTitle=lit("false")),
        "valueAxis": obj(fontSize=lit("13D"), titleFontSize=lit("14D"), showAxisTitle=lit("false"),
                         gridlineColor=color("#E2E5E9")),
        "legend": obj(show=lit("false")),
        "labels": obj(show=lit("false")),
    }
    objects.update(overrides.pop("objects", {}))
    vco = vco_standard()
    vco.update(overrides.pop("vco", {}))
    return {
        "$schema": f"{SCHEMA_BASE}/visualContainer/2.9.0/schema.json",
        "name": name,
        "position": {"x": x, "y": y, "z": 1000 + tab // 1000, "height": h, "width": w, "tabOrder": tab},
        "visual": {
            "visualType": "clusteredColumnChart",
            "query": {"queryState": {
                "Category": {"projections": [column_field("Project", "Name")]},
                "Y": {"projections": [measure_field("Sales", "Total Sales")]}}},
            "objects": objects, "visualContainerObjects": vco},
    }


def card(name, x, y, w=456, h=144, tab=1000, value_size="40D"):
    return {
        "$schema": f"{SCHEMA_BASE}/visualContainer/2.9.0/schema.json",
        "name": name,
        "position": {"x": x, "y": y, "z": 1000, "height": h, "width": w, "tabOrder": tab},
        "visual": {
            "visualType": "cardVisual",
            "query": {"queryState": {"Data": {"projections": [measure_field("Sales", "Total Sales")]}}},
            "objects": {
                "value": obj(fontSize=lit(value_size), fontFamily=lit("'Segoe UI Semibold'")),
                "label": obj(fontSize=lit("16D")),
            },
            "visualContainerObjects": vco_standard(alt="KPI card"),
        },
    }


def make_report(base: Path, pages, with_theme=True, name="Fixture"):
    """pages: list of dicts {name, width, height, visuals:[visual json], extra: dict merged into page.json}."""
    report = base / f"{name}.Report"
    definition = report / "definition"
    (definition / "pages").mkdir(parents=True, exist_ok=True)
    (report / ".platform").write_text(json.dumps({
        "$schema": "https://developer.microsoft.com/json-schemas/fabric/gitIntegration/platformProperties/2.0.0/schema.json",
        "metadata": {"type": "Report", "displayName": name},
        "config": {"version": "2.0", "logicalId": "00000000-0000-0000-0000-000000000001"}}), encoding="utf-8")
    (report / "definition.pbir").write_text(json.dumps({
        "$schema": f"{SCHEMA_BASE.rsplit('/definition', 1)[0]}/definitionProperties/2.0.0/schema.json",
        "version": "4.0",
        "datasetReference": {"byPath": {"path": f"../{name}.SemanticModel"}},
    }), encoding="utf-8")
    (definition / "version.json").write_text(json.dumps({
        "$schema": f"{SCHEMA_BASE}/versionMetadata/1.0.0/schema.json", "version": "2.0.0"}), encoding="utf-8")
    report_json = {
        "$schema": f"{SCHEMA_BASE}/report/3.3.0/schema.json",
        "themeCollection": {"baseTheme": {
            "name": "Fluent2-CY26SU10",
            "reportVersionAtImport": {"visual": "2.11.0", "report": "3.4.0", "page": "2.3.1"},
            "type": "SharedResources"}},
        "resourcePackages": [],
        "settings": {"useStylableVisualContainerHeader": True},
    }
    scaffold_theme = ROOT / "tests" / "fixtures" / "BaseTheme-Fluent2.json"
    if scaffold_theme.exists():
        target = report / "StaticResources" / "SharedResources" / "BaseThemes" / "Fluent2-CY26SU10.json"
        target.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy(scaffold_theme, target)
        report_json["resourcePackages"].append({
            "name": "SharedResources", "type": "SharedResources",
            "items": [{"name": "Fluent2-CY26SU10", "path": "BaseThemes/Fluent2-CY26SU10.json", "type": "BaseTheme"}]})
    if with_theme:
        theme = json.loads((ROOT / "themes" / "enterprise-powerbi-theme.json").read_text(encoding="utf-8"))
        theme["name"] = THEME_FILE
        target = report / "StaticResources" / "RegisteredResources" / THEME_FILE
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(json.dumps(theme), encoding="utf-8")
        report_json["themeCollection"]["customTheme"] = {
            "name": THEME_FILE, "type": "RegisteredResources",
            "reportVersionAtImport": {"visual": "2.11.0", "report": "3.4.0", "page": "2.3.1"}}
        report_json["resourcePackages"].append({
            "name": "RegisteredResources", "type": "RegisteredResources",
            "items": [{"name": THEME_FILE, "path": THEME_FILE, "type": "CustomTheme"}]})
    (definition / "report.json").write_text(json.dumps(report_json), encoding="utf-8")
    ids = []
    for index, page in enumerate(pages):
        page_id = f"page{index:016d}"[:20]
        ids.append(page_id)
        page_dir = definition / "pages" / page_id
        page_dir.mkdir(parents=True, exist_ok=True)
        page_json = {
            "$schema": f"{SCHEMA_BASE}/page/2.1.0/schema.json", "name": page_id,
            "displayName": page.get("name", f"Page {index + 1}"), "displayOption": page.get("displayOption", "FitToPage"),
            "height": page.get("height", 1080), "width": page.get("width", 1920),
        }
        page_json.update(copy.deepcopy(page.get("extra", {})))
        (page_dir / "page.json").write_text(json.dumps(page_json), encoding="utf-8")
        for visual in page.get("visuals", []):
            vdir = page_dir / "visuals" / visual["name"]
            vdir.mkdir(parents=True, exist_ok=True)
            (vdir / "visual.json").write_text(json.dumps(visual), encoding="utf-8")
    (definition / "pages" / "pages.json").write_text(json.dumps({
        "$schema": f"{SCHEMA_BASE}/pagesMetadata/1.1.0/schema.json", "pageOrder": ids, "activePageName": ids[0]}),
        encoding="utf-8")
    return report
