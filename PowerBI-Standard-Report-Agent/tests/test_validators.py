"""Tests for the validation scripts using valid and invalid examples (stdlib unittest only)."""
from __future__ import annotations

import datetime as dt
import importlib.util
import json
import shutil
import tempfile
import unittest
from pathlib import Path

from tests.helpers import ROOT, card, column_chart, color, lit, make_report, obj

SCRIPTS = ROOT / "scripts"


def load(script_name):
    spec = importlib.util.spec_from_file_location(script_name.replace("-", "_"), SCRIPTS / f"{script_name}.py")
    module = importlib.util.module_from_spec(spec)
    import sys
    sys.path.insert(0, str(SCRIPTS))
    spec.loader.exec_module(module)
    return module


report_mod = load("validate-report")
model_mod = load("validate-semantic-model")
compliance_mod = load("generate-compliance-report")


def run_report(report_dir, *extra, exceptions=None):
    out = Path(tempfile.mkdtemp()) / "r.json"
    args = [str(report_dir), "--output-json", str(out), "--skip-cli"]
    args += ["--exceptions", str(exceptions)] if exceptions else ["--exceptions", str(ROOT / "none.json")]
    args += list(extra)
    code = report_mod.main(args)
    return code, json.loads(out.read_text(encoding="utf-8"))["results"]


def statuses(results, check_id, status):
    return [r for r in results if r["checkId"] == check_id and r["status"] == status]


def exec_page(visuals, **page):
    return {"name": "Exec", "visuals": visuals, **page}


def good_visuals():
    xs = [24, 496, 968, 1440]
    visuals = [card(f"card{i:016d}", x, 184, tab=1000 * (i + 1)) for i, x in enumerate(xs)]
    visuals += [column_chart("chart0000000000000001", 24, 344, 928, 336, tab=5000),
                column_chart("chart0000000000000002", 968, 344, 928, 336, tab=6000)]
    return visuals


class ReportValidatorTests(unittest.TestCase):
    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, self.tmp, ignore_errors=True)

    def build(self, visuals=None, **kwargs):
        page = exec_page(visuals if visuals is not None else good_visuals(), **kwargs.pop("page", {}))
        return make_report(self.tmp, [page], **kwargs)

    def test_valid_report_has_no_failures(self):
        code, results = run_report(self.build())
        self.assertEqual(code, 0, [r for r in results if r["status"] == "FAIL"])
        self.assertTrue(statuses(results, "PG-001", "PASS"))
        self.assertTrue(statuses(results, "VZ-005", "PASS"))

    def test_wrong_canvas_size_fails(self):
        code, results = run_report(self.build(page={"width": 1280, "height": 720}))
        self.assertEqual(code, 1)
        self.assertTrue(statuses(results, "PG-001", "FAIL"))
        self.assertTrue(statuses(results, "PG-002", "FAIL"))

    def test_tooltip_page_is_exempt_from_canvas_size(self):
        report = self.build([], page={"width": 320, "height": 240, "extra": {"type": "Tooltip"}})
        code, results = run_report(report)
        self.assertFalse(statuses(results, "PG-002", "FAIL"))

    def test_visual_outside_canvas_fails(self):
        visuals = good_visuals()
        visuals[-1]["position"]["x"] = 1500
        code, results = run_report(self.build(visuals))
        self.assertTrue(statuses(results, "VZ-001", "FAIL"))
        self.assertTrue(statuses(results, "VZ-002", "FAIL"))

    def test_overlapping_visuals_fail(self):
        visuals = good_visuals()
        visuals[-1]["position"]["x"] = 900
        code, results = run_report(self.build(visuals))
        self.assertTrue(statuses(results, "VZ-003", "FAIL"))

    def test_tight_spacing_fails(self):
        visuals = good_visuals()
        visuals[-1]["position"]["x"] = 960
        visuals[-1]["position"]["width"] = 936
        code, results = run_report(self.build(visuals))
        self.assertTrue(statuses(results, "VZ-005", "FAIL"))

    def test_unequal_card_heights_fail(self):
        visuals = good_visuals()
        visuals[1]["position"]["height"] = 120
        code, results = run_report(self.build(visuals))
        self.assertTrue(statuses(results, "VZ-007", "FAIL"))

    def test_undersized_chart_fails(self):
        visuals = good_visuals()
        visuals[-1]["position"].update(width=300, height=200)
        code, results = run_report(self.build(visuals))
        self.assertTrue(statuses(results, "VZ-006", "FAIL"))

    def test_kpi_value_size_outside_range_fails(self):
        visuals = good_visuals()
        visuals[0] = card("card0000000000000000", 24, 184, value_size="30D")
        code, results = run_report(self.build(visuals))
        self.assertTrue(statuses(results, "CARD-VALUE-SIZE", "FAIL"))

    def test_chart_font_size_violation_fails(self):
        visuals = good_visuals()
        visuals[-1]["visual"]["objects"]["categoryAxis"] = obj(fontSize=lit("9D"), showAxisTitle=lit("false"))
        code, results = run_report(self.build(visuals))
        self.assertTrue(statuses(results, "CHART-CATAXIS-LABEL-SIZE", "FAIL"))

    def test_unapproved_color_fails(self):
        visuals = good_visuals()
        visuals[-1]["visual"]["objects"]["dataPoint"] = obj(defaultColor=color("#FF00FF"))
        code, results = run_report(self.build(visuals))
        self.assertTrue(statuses(results, "CL-001", "FAIL"))

    def test_low_contrast_text_fails(self):
        visuals = good_visuals()
        visuals[-1]["visual"]["objects"]["labels"] = obj(show=lit("true"), fontSize=lit("13D"), color=color("#9CA3AF"))
        code, results = run_report(self.build(visuals))
        self.assertTrue(statuses(results, "CL-002", "FAIL"))

    def test_missing_alt_text_fails(self):
        visuals = good_visuals()
        visuals[-1]["visual"]["visualContainerObjects"].pop("general")
        code, results = run_report(self.build(visuals))
        self.assertTrue(statuses(results, "AC-001", "FAIL"))

    def test_missing_theme_fails_and_unresolved_values_are_not_verified(self):
        visuals = good_visuals()
        visuals[-1]["visual"]["visualContainerObjects"].pop("border")
        code, results = run_report(self.build(visuals, with_theme=False))
        self.assertTrue(statuses(results, "TH-001", "FAIL"))
        unresolved = statuses(results, "VC-BORDER-RADIUS", "NOT VERIFIED")
        self.assertTrue(unresolved)

    def test_property_inherited_from_registered_theme_is_resolved(self):
        visuals = good_visuals()
        visuals[-1]["visual"]["visualContainerObjects"].pop("border")
        code, results = run_report(self.build(visuals))
        self.assertTrue(any("theme" in r.get("note", "") for r in statuses(results, "VC-BORDER-RADIUS", "PASS")))

    def test_approved_exception_suppresses_failure(self):
        visuals = good_visuals()
        visuals[-1]["position"]["x"] = 900
        report = self.build(visuals)
        exceptions = self.tmp / "exceptions.json"
        exceptions.write_text(json.dumps({"exceptions": [{
            "checkId": "VZ-003", "page": "Exec", "object": "*", "reason": "Intentional layered design",
            "approvedBy": "Design Authority", "approvedOn": "2026-12-01", "expires": "2999-01-01"}]}), encoding="utf-8")
        code, results = run_report(report, exceptions=exceptions)
        self.assertFalse(statuses(results, "VZ-003", "FAIL"))
        self.assertTrue([r for r in results if r["checkId"] == "VZ-003" and r.get("exception")])

    def test_expired_or_incomplete_exception_is_ignored(self):
        visuals = good_visuals()
        visuals[-1]["position"]["x"] = 900
        report = self.build(visuals)
        exceptions = self.tmp / "exceptions.json"
        exceptions.write_text(json.dumps({"exceptions": [
            {"checkId": "VZ-003", "reason": "expired", "approvedBy": "A", "approvedOn": "2020-01-01", "expires": "2021-01-01"},
            {"checkId": "VZ-003", "reason": "no approver"}]}), encoding="utf-8")
        code, results = run_report(report, exceptions=exceptions)
        self.assertTrue(statuses(results, "VZ-003", "FAIL"))

    def test_cli_schema_checks_are_not_verified_when_skipped(self):
        code, results = run_report(self.build())
        self.assertTrue(statuses(results, "SC-001", "NOT VERIFIED"))
        self.assertTrue(statuses(results, "MV-001", "NOT VERIFIED"))

    def test_missing_path_returns_usage_error(self):
        self.assertEqual(report_mod.main([str(self.tmp / "missing"), "--skip-cli"]), 2)

    @unittest.skipUnless(report_mod.locate_cli(), "powerbi-report-author CLI not installed")
    def test_cli_schema_validation_passes_for_valid_fixture_and_flags_unsupported_object(self):
        report = self.build()
        out = self.tmp / "cli.json"
        code = report_mod.main([str(report), "--output-json", str(out), "--exceptions", str(ROOT / "none.json")])
        results = json.loads(out.read_text(encoding="utf-8"))["results"]
        self.assertEqual(code, 0, [r for r in results if r["status"] == "FAIL"])
        self.assertTrue(statuses(results, "SC-001", "PASS"))
        self.assertTrue(statuses(results, "SC-002", "PASS"))
        visual_file = next(report.rglob("chart0000000000000002/visual.json"))
        data = json.loads(visual_file.read_text(encoding="utf-8"))
        data["visual"]["objects"]["notARealObject"] = obj(show=lit("true"))
        visual_file.write_text(json.dumps(data), encoding="utf-8")
        code = report_mod.main([str(report), "--output-json", str(out), "--exceptions", str(ROOT / "none.json")])
        results = json.loads(out.read_text(encoding="utf-8"))["results"]
        self.assertEqual(code, 1)
        self.assertTrue(statuses(results, "SC-002", "FAIL"))


class SemanticModelValidatorTests(unittest.TestCase):
    def run_model(self, fixture):
        out = Path(tempfile.mkdtemp()) / "m.json"
        code = model_mod.main([str(ROOT / "tests" / "fixtures" / fixture), "--output-json", str(out),
                               "--exceptions", str(ROOT / "none.json")])
        return code, json.loads(out.read_text(encoding="utf-8"))["results"]

    def test_valid_model_has_no_failures(self):
        code, results = self.run_model("model_valid")
        self.assertEqual(code, 0, [r for r in results if r["status"] == "FAIL"])
        self.assertTrue(statuses(results, "SM-002", "PASS"))
        self.assertTrue(statuses(results, "SM-004", "PASS"))
        self.assertTrue(statuses(results, "SM-014", "PASS"))
        self.assertFalse(statuses(results, "SM-010", "WARNING"), "FORMAT in a dynamic title measure is intended")

    def test_invalid_model_reports_expected_failures(self):
        code, results = self.run_model("model_invalid")
        self.assertEqual(code, 1)
        failed = {(r["checkId"], r["object"]) for r in results if r["status"] == "FAIL"}
        for expected in [("SM-001", "Sales[m_total]"), ("SM-002", "Sales[m_total]"), ("SM-005", "Sales[m_total]"),
                         ("SM-006", "Sales[m_total]"), ("SM-006", "Sales[Margin Pct]"), ("SM-003", "Sales[Net Amount]"),
                         ("SM-004", "Calendar"), ("SM-008", "Sales[Missing Column Total]")]:
            self.assertIn(expected, failed)
        warned = {(r["checkId"], r["object"]) for r in results if r["status"] == "WARNING"}
        for expected in [("SM-011", "Sales[Unfiltered Sales]"), ("SM-012", "Sales[Margin Pct]"),
                         ("SM-009", "Sales[ProjectKey]"), ("SM-013", "Sales[Project Number]"),
                         ("SM-014", "model"), ("SM-015", "sales-project")]:
            self.assertIn(expected, warned)

    def test_security_and_logic_checks_are_never_reported_as_pass(self):
        _, results = self.run_model("model_valid")
        self.assertTrue(statuses(results, "SM-016", "NOT VERIFIED"))
        self.assertTrue(statuses(results, "SM-017", "NOT VERIFIED"))

    def test_parser_handles_doc_comments_and_multiline_expressions(self):
        model = model_mod.Model(model_mod.Model.locate(ROOT / "tests" / "fixtures" / "model_valid"))
        measures = {m.name: m for _, m in model.measures}
        self.assertIn("Total posted sales", measures["Total Sales"].description)
        budget = measures["Sales % of Budget"]
        self.assertIn("DIVIDE(_sales, _budget)", budget.expression)
        self.assertEqual(budget.props["formatString"], "0.0%")
        self.assertEqual(budget.props["displayFolder"], "02 - Financial\\Budget")
        self.assertTrue(model.is_calculated_table(model.tables["Calendar"]))
        self.assertFalse(model.is_calculated_table(model.tables["Sales"]))

    def test_unsupported_or_missing_model_returns_usage_error(self):
        empty = Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, empty, ignore_errors=True)
        self.assertEqual(model_mod.main([str(empty)]), 2)


class ComplianceReportTests(unittest.TestCase):
    def test_score_uses_only_verified_applicable_checks(self):
        cfg = report_mod.Config()
        results = [
            {"status": "PASS", "severity": "major"}, {"status": "FAIL", "severity": "major"},
            {"status": "WARNING", "severity": "minor"}, {"status": "NOT VERIFIED", "severity": "critical"},
            {"status": "NOT APPLICABLE", "severity": "major"},
        ]
        summary = report_mod.compute_score(results, cfg.tokens)
        self.assertEqual(summary["complianceScorePercent"], round((3 + 0.5) / (3 + 3 + 1) * 100, 1))
        self.assertEqual(summary["validationCoveragePercent"], 75.0)
        self.assertEqual(summary["verifiedChecks"], 3)

    def test_generates_markdown_and_json(self):
        tmp = Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, tmp, ignore_errors=True)
        model_out = tmp / "model.json"
        model_mod.main([str(ROOT / "tests" / "fixtures" / "model_invalid"), "--output-json", str(model_out),
                        "--exceptions", str(ROOT / "none.json")])
        code = compliance_mod.main(["--inputs", str(model_out), "--out-dir", str(tmp / "out"), "--name", "Fixture"])
        self.assertEqual(code, 1, "invalid model must not meet thresholds")
        payload = json.loads((tmp / "out" / "compliance-report.json").read_text(encoding="utf-8"))
        self.assertFalse(payload["summary"]["meetsThresholds"])
        markdown = (tmp / "out" / "compliance-report.md").read_text(encoding="utf-8")
        self.assertIn("Failures", markdown)
        self.assertIn("Validation coverage", markdown)

    def test_rejects_non_result_file(self):
        tmp = Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, tmp, ignore_errors=True)
        bad = tmp / "bad.json"
        bad.write_text("{}", encoding="utf-8")
        self.assertEqual(compliance_mod.main(["--inputs", str(bad), "--out-dir", str(tmp)]), 2)


if __name__ == "__main__":
    unittest.main()
