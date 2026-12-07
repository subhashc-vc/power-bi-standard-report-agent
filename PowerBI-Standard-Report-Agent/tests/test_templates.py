"""Layout checks for the report template specifications in templates/*/layout.json."""
import functools
import json
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
TEMPLATES = [
    "executive-dashboard",
    "operational-dashboard",
    "detailed-analysis",
    "visual-component-library",
]
GRID_TEMPLATES = TEMPLATES[:3]
EXPECTED_KPI_COUNT = {
    "executive-dashboard": {"Executive Summary": 4},
    "operational-dashboard": {"Operations Overview": 6},
    "detailed-analysis": {"Detailed Analysis": 3},
}
ALLOWED_VISUAL_TYPES = {
    "cardVisual", "clusteredColumnChart", "clusteredBarChart", "lineChart", "donutChart", "tableEx",
    "pivotTable", "slicer", "advancedSlicerVisual", "textbox", "image", "actionButton", "pageNavigator",
    "bookmarkNavigator", "scatterChart", "waterfallChart", "azureMap", "gauge", "kpi", "treemap", "funnel",
    "ribbonChart", "columnChart", "barChart", "areaChart", "stackedAreaChart", "lineClusteredColumnComboChart",
    "pieChart", "decompositionTreeVisual", "keyDriversVisual", "shape", "multiRowCard",
}
HEADER_ROLES = {"header-logo": "logo", "page-title": "pageTitle", "page-navigator": "pageNavigation"}
FOOTER_ROLES = {"footer": "footerText", "last-refresh": "lastRefresh"}
NAVIGATION_TYPES = {"pageNavigator", "bookmarkNavigator", "actionButton"}
STANDARD_PAGE_ROLES = {"header-logo", "page-title", "page-navigator", "footer", "last-refresh"}


def load_json(path):
    with open(path, encoding="utf-8") as handle:
        return json.load(handle)


TOKENS = load_json(ROOT / "config" / "design-tokens.json")
STANDARDS = load_json(ROOT / "config" / "visual-standards.json")
LAYOUT = TOKENS["layout"]
DERIVED = LAYOUT["derived"]
ZONES = LAYOUT["zones"]
TOL = LAYOUT["spacingTolerance"]
GAP = LAYOUT["horizontalSpacing"]
SNAP = LAYOUT["gridSnapTolerance"]
CANVAS = TOKENS["canvas"]
TOOLTIP = CANVAS["specialPurposePages"]["tooltip"]
SLICER_VARIANTS = {
    (v["width"], v["height"])
    for v in STANDARDS["sizeVariants"]["slicer"].values()
    if isinstance(v, dict)
}
GRID_X = [24 + i * (DERIVED["columnWidth"] + LAYOUT["horizontalSpacing"]) for i in range(LAYOUT["gridColumns"])]
SPAN_WIDTHS = list(DERIVED["columnSpanWidths"].values())


def right(v):
    return v["x"] + v["width"]


def bottom(v):
    return v["y"] + v["height"]


def is_background(v):
    return v.get("layer") == "background"


def entries_for(visual_type):
    return [e for e in STANDARDS["visualTypes"].values() if visual_type in e["pbir"]]


def slot(group, name):
    s = LAYOUT[group][name]
    return {"x": s["x"], "y": s["y"], "width": s["width"], "height": s["height"]}


def geometry(v):
    return {k: v[k] for k in ("x", "y", "width", "height")}


def overlap_1d(a0, a1, b0, b1):
    return min(a1, b1) - max(a0, b0) > 0


def in_page_body(v):
    return ZONES["slicerBand"]["y"] <= v["y"] and bottom(v) <= DERIVED["contentBottom"]


def per_page(templates=None, kind=None):
    """Run the decorated check as a subTest for every template page."""

    def decorator(check):
        @functools.wraps(check)
        def runner(self):
            ran = 0
            for name, layout in self.layouts.items():
                if templates is not None and name not in templates:
                    continue
                for page in layout["pages"]:
                    if kind is not None and page["kind"] != kind:
                        continue
                    ran += 1
                    with self.subTest(template=name, page=page["name"]):
                        check(self, name, page)
            self.assertGreater(ran, 0, "no pages were checked")

        return runner

    return decorator


class TemplateLayoutTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.layouts = {n: load_json(ROOT / "templates" / n / "layout.json") for n in TEMPLATES}

    def test_template_metadata(self):
        for name, layout in self.layouts.items():
            with self.subTest(template=name):
                self.assertEqual(layout["template"], name)
                self.assertEqual(layout["version"], "1.0.0")
                self.assertEqual(layout["canvas"], {"width": CANVAS["width"], "height": CANVAS["height"]})
                names = [p["name"] for p in layout["pages"]]
                self.assertEqual(len(names), len(set(names)), "duplicate page names")

    @per_page()
    def test_page_sizes(self, name, page):
        self.assertIn(page["kind"], ("standard", "tooltip"))
        if page["kind"] == "standard":
            self.assertEqual((page["width"], page["height"]), (CANVAS["width"], CANVAS["height"]))
        else:
            self.assertEqual((page["width"], page["height"]), (TOOLTIP["width"], TOOLTIP["height"]))

    @per_page()
    def test_ids_types_and_numbers(self, name, page):
        ids = [v["id"] for v in page["visuals"]]
        self.assertEqual(len(ids), len(set(ids)), "duplicate visual ids")
        for v in page["visuals"]:
            self.assertIn(v["visualType"], ALLOWED_VISUAL_TYPES, v["id"])
            self.assertTrue(v["purposePlaceholder"], v["id"])
            for key in ("x", "y", "width", "height"):
                self.assertGreaterEqual(v[key], 0, f"{v['id']}.{key}")
                self.assertEqual(round(v[key], 2), v[key], f"{v['id']}.{key} has more than 2 decimals")

    @per_page()
    def test_inside_page_bounds(self, name, page):
        for v in page["visuals"]:
            self.assertLessEqual(right(v), page["width"] + 0.01, v["id"])
            self.assertLessEqual(bottom(v), page["height"] + 0.01, v["id"])

    @per_page(kind="standard")
    def test_zones_and_margins(self, name, page):
        header, footer = ZONES["header"], ZONES["footer"]
        band, content = ZONES["slicerBand"], ZONES["content"]
        for v in page["visuals"]:
            vid = v["id"]
            if is_background(v):
                in_header = v["y"] >= header["y"] and bottom(v) <= header["y"] + header["height"]
                in_footer = v["y"] >= footer["y"] and bottom(v) <= footer["y"] + footer["height"]
                self.assertTrue(in_header or in_footer, f"{vid}: background outside header/footer")
            elif v["role"] in HEADER_ROLES:
                self.assertEqual(geometry(v), slot("headerSlots", HEADER_ROLES[v["role"]]), vid)
            elif v["role"] in FOOTER_ROLES:
                self.assertEqual(geometry(v), slot("footerSlots", FOOTER_ROLES[v["role"]]), vid)
            else:
                self.assertGreaterEqual(v["x"], DERIVED["contentLeft"], vid)
                self.assertLessEqual(right(v), DERIVED["contentRight"] + 0.01, vid)
                in_band = v["y"] >= band["y"] and bottom(v) <= band["y"] + band["height"]
                in_content = v["y"] >= content["y"] and bottom(v) <= content["y"] + content["height"]
                self.assertTrue(in_band or in_content, f"{vid}: not inside slicer band or content zone")

    @per_page(kind="standard")
    def test_required_chrome(self, name, page):
        by_role = {v["role"]: v["visualType"] for v in page["visuals"]}
        self.assertTrue(STANDARD_PAGE_ROLES <= set(by_role), f"missing {STANDARD_PAGE_ROLES - set(by_role)}")
        self.assertEqual(by_role["header-logo"], "image")
        self.assertEqual(by_role["page-title"], "textbox")
        self.assertEqual(by_role["page-navigator"], "pageNavigator")
        self.assertEqual(by_role["footer"], "textbox")
        self.assertEqual(by_role["last-refresh"], "textbox")

    @per_page()
    def test_no_overlaps(self, name, page):
        vs = [v for v in page["visuals"] if not is_background(v)]
        for i, a in enumerate(vs):
            for b in vs[i + 1:]:
                clash = overlap_1d(a["x"], right(a), b["x"], right(b)) and overlap_1d(
                    a["y"], bottom(a), b["y"], bottom(b)
                )
                self.assertFalse(clash, f"{a['id']} overlaps {b['id']}")

    @per_page()
    def test_minimum_and_maximum_sizes(self, name, page):
        for v in page["visuals"]:
            entries = entries_for(v["visualType"])
            self.assertTrue(entries, f"{v['id']}: no visualTypes entry for {v['visualType']}")
            w, h = v["width"], v["height"]
            fitting = [e for e in entries if w >= e["min"][0] and h >= e["min"][1]]
            self.assertTrue(fitting, f"{v['id']} {w}x{h} is below the minimum for {v['visualType']}")
            within_max = any(
                w <= e["maxPractical"][0] + 0.01 and h <= e["maxPractical"][1] + 0.01 for e in fitting
            )
            self.assertTrue(within_max, f"{v['id']} {w}x{h} exceeds the practical maximum")

    @per_page(kind="standard")
    def test_slicer_band(self, name, page):
        band = ZONES["slicerBand"]
        slicers = [v for v in page["visuals"] if v["role"] == "slicer" and v["y"] < DERIVED["contentTop"]]
        for v in slicers:
            self.assertIn((v["width"], v["height"]), SLICER_VARIANTS, f"{v['id']} is not a slicer size variant")
            self.assertEqual(v["y"], band["y"], v["id"])
        if not slicers:
            return
        self.assertEqual(min(v["x"] for v in slicers), DERIVED["contentLeft"])
        reset = [v for v in page["visuals"] if v["id"] == "reset-filters-button"]
        self.assertEqual(len(reset), 1, "pages with a slicer band need a reset button")
        r = reset[0]
        self.assertEqual(r["visualType"], "actionButton")
        self.assertEqual((r["width"], r["height"]), (160, 40))
        self.assertEqual(r["y"], band["y"] + (band["height"] - r["height"]) / 2)
        self.assertEqual(right(r), DERIVED["contentRight"])

    @per_page(kind="standard")
    def test_horizontal_gaps(self, name, page):
        vs = [
            v for v in page["visuals"]
            if not is_background(v) and in_page_body(v) and v["visualType"] != "actionButton"
        ]
        for a in vs:
            neighbours = [
                b for b in vs
                if b is not a and b["x"] >= right(a) - TOL and overlap_1d(a["y"], bottom(a), b["y"], bottom(b))
            ]
            if neighbours:
                gap = min(b["x"] for b in neighbours) - right(a)
                self.assertAlmostEqual(gap, GAP, delta=TOL, msg=f"gap right of {a['id']} is {gap:.2f}")

    @per_page()
    def test_vertical_gaps(self, name, page):
        vs = [v for v in page["visuals"] if not is_background(v)]
        if page["kind"] == "standard":
            vs = [v for v in vs if in_page_body(v)]
        for a in vs:
            below = [
                b for b in vs
                if b is not a and b["y"] >= bottom(a) - TOL and overlap_1d(a["x"], right(a), b["x"], right(b))
            ]
            if below:
                gap = min(b["y"] for b in below) - bottom(a)
                self.assertGreaterEqual(gap, GAP - TOL, f"vertical gap below {a['id']} is {gap:.2f}")

    @per_page()
    def test_kpi_cards_in_a_row_have_equal_heights(self, name, page):
        rows = {}
        for v in page["visuals"]:
            if v["role"] == "kpi-card":
                rows.setdefault(v["y"], []).append(v)
        for y, cards in rows.items():
            self.assertEqual(len({c["height"] for c in cards}), 1, f"KPI row at y={y}")
        expected = EXPECTED_KPI_COUNT.get(name, {}).get(page["name"])
        if expected is not None:
            self.assertEqual(sum(len(c) for c in rows.values()), expected)

    @per_page(templates=GRID_TEMPLATES, kind="standard")
    def test_dashboard_templates_snap_to_grid_and_tile_rows(self, name, page):
        for v in page["visuals"]:
            if is_background(v) or not in_page_body(v) or v["role"] in ("slicer", "button"):
                continue
            self.assertTrue(any(abs(v["x"] - g) <= SNAP for g in GRID_X), f"{v['id']} x={v['x']}")
            self.assertTrue(any(abs(v["width"] - s) <= SNAP for s in SPAN_WIDTHS), f"{v['id']} width={v['width']}")
            if v["role"] == "kpi-card":
                self.assertEqual((v["y"], v["height"]), (184, 144), v["id"])
            elif v["role"] in ("chart", "table", "matrix"):
                self.assertIn(v["y"], (344, 696), v["id"])
                self.assertIn(v["height"], (336, 688), v["id"])

    @per_page()
    def test_z_order_and_tab_order(self, name, page):
        vs = page["visuals"]
        zs = [v["z"] for v in vs]
        self.assertEqual(len(zs), len(set(zs)), "duplicate z values")
        backgrounds = [v for v in vs if is_background(v)]
        others = [v for v in vs if not is_background(v)]
        nav = [v for v in others if v["visualType"] in NAVIGATION_TYPES]
        ordinary = [v for v in others if v["visualType"] not in NAVIGATION_TYPES]
        if backgrounds:
            self.assertLess(max(v["z"] for v in backgrounds), min(v["z"] for v in others))
        if nav:
            self.assertGreater(min(v["z"] for v in nav), max(v["z"] for v in ordinary))
        ordinary_z = [v["z"] for v in ordinary]
        self.assertEqual(ordinary_z, list(range(1000, 1000 + len(ordinary_z))), "ordinary z starts at 1000, step 1")
        for v in backgrounds:
            self.assertNotIn("tabOrder", v, f"{v['id']}: decorative layers are not in the tab order")
        tabs = [v["tabOrder"] for v in others]
        self.assertEqual(tabs, list(range(1000, 1000 * (len(tabs) + 1), 1000)), "tabOrder starts at 1000, step 1000")


if __name__ == "__main__":
    unittest.main()
