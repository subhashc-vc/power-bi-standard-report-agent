"""Consistency tests for the configuration files and the Power BI theme."""
from __future__ import annotations

import json
import re
import unittest

from jsonschema import Draft7Validator

from tests.helpers import ROOT


def load(*parts):
    return json.loads(ROOT.joinpath(*parts).read_text(encoding="utf-8"))


class ConfigTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tokens = load("config", "design-tokens.json")
        cls.visuals = load("config", "visual-standards.json")
        cls.formats = load("config", "data-format-standards.json")

    def resolve(self, dotted):
        node = self.tokens
        for part in dotted.split("."):
            node = node[part]
        return node

    def test_all_rule_references_resolve(self):
        for rule in self.visuals["formattingRules"]:
            with self.subTest(rule=rule["id"]):
                for key in ("expectedRef", "minRef", "maxRef", "defaultRef"):
                    if key in rule:
                        self.assertIsNotNone(self.resolve(rule[key]))
                applies = rule["appliesTo"]
                if isinstance(applies, str):
                    self.assertIn(applies, self.visuals["groups"])

    def test_rule_ids_are_unique(self):
        ids = [r["id"] for r in self.visuals["formattingRules"]]
        self.assertEqual(len(ids), len(set(ids)))

    def test_grid_arithmetic_matches_derived_values(self):
        layout = self.tokens["layout"]
        width = self.tokens["canvas"]["width"] - 2 * layout["outerMargin"]
        column = (width - 11 * layout["horizontalSpacing"]) / 12
        self.assertAlmostEqual(column, layout["derived"]["columnWidth"], places=3)
        for span, expected in layout["derived"]["columnSpanWidths"].items():
            n = int(span)
            self.assertAlmostEqual(n * column + (n - 1) * layout["horizontalSpacing"], expected, places=1)
        self.assertEqual(144 + 16 + 336 + 16 + 336, layout["derived"]["contentHeight"])

    def test_palette_values_are_hex(self):
        colors = self.tokens["colors"]
        for key in ("categorical", "sequential", "diverging"):
            for value in colors[key]:
                self.assertRegex(value, r"^#[0-9A-F]{6}$")

    def test_regexes_compile_and_behave(self):
        naming = self.formats["semanticModel"]
        measure = re.compile(naming["naming"]["measureNameRegex"])
        self.assertTrue(measure.match("Total Sales"))
        self.assertTrue(measure.match("% Complete"))
        self.assertFalse(measure.match("total sales"))
        folder = re.compile(naming["displayFolders"]["regex"])
        self.assertTrue(folder.match("01 - Base Measures"))
        self.assertTrue(folder.match("02 - Financial\\Budget"))
        for pattern in naming["dataTypes"]["identifierNamePatterns"]:
            compiled = re.compile(pattern)
            self.assertTrue(compiled.search("Project ID"))
            self.assertFalse(compiled.search("Project Grid"))
        for pattern in naming["hiddenTechnicalColumns"]["namePatterns"]:
            re.compile(pattern)
        self.assertFalse(any(re.search(p, "Resort") for p in naming["hiddenTechnicalColumns"]["namePatterns"]))

    def test_theme_matches_schema_and_tokens(self):
        schema = load("themes", "schema", "reportThemeSchema-2.160.json")
        theme = load("themes", "enterprise-powerbi-theme.json")
        errors = [e.message for e in Draft7Validator(schema).iter_errors(theme)]
        self.assertEqual(errors, [])
        self.assertEqual([c.upper() for c in theme["dataColors"]], self.tokens["colors"]["categorical"])
        self.assertEqual(theme["visualStyles"]["page"]["*"]["background"][0]["color"]["solid"]["color"],
                         self.tokens["colors"]["pageBackground"])
        border = theme["visualStyles"]["*"]["*"]["border"][0]
        self.assertEqual(border["radius"], self.tokens["surfaces"]["visualCornerRadius"])
        title = theme["visualStyles"]["*"]["*"]["title"][0]
        self.assertEqual(title["fontSize"], self.tokens["typography"]["components"]["visualTitle"]["size"])


if __name__ == "__main__":
    unittest.main()
