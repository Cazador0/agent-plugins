#!/usr/bin/env python3
"""Test suite for the shipped templates. Run: python3 scripts/test_templates.py"""
import json
import unittest
from pathlib import Path

from lint_templates import lint
from render_template import render

ROOT = Path(__file__).resolve().parent.parent
TEMPLATES = sorted((ROOT / "templates").glob("*.md"))
EXAMPLES = ROOT / "examples"
FIXTURES = Path(__file__).resolve().parent / "fixtures"


class TemplateStandard(unittest.TestCase):
    def test_every_template_passes_lint(self):
        for t in TEMPLATES:
            with self.subTest(template=t.name):
                self.assertEqual(lint(t), [])

    def test_required_artifacts_ship(self):
        names = {t.stem for t in TEMPLATES}
        for n in ["research-paper", "create-prompt", "implementation-plan", "new-template",
                  "prompt-template", "record", "prompt-skeleton"]:
            self.assertIn(n, names)

    def test_lint_catches_a_bad_template(self):
        probs = " ".join(lint(FIXTURES / "bad-template.md"))
        for expected in ["declared but never used", "used but not declared",
                         "first section", "filler phrase"]:
            self.assertIn(expected, probs)


class Rendering(unittest.TestCase):
    def test_every_example_renders_completely(self):
        for values_file in sorted(EXAMPLES.glob("*.values.json")):
            name = values_file.name.replace(".values.json", "")
            with self.subTest(template=name):
                out, missing = render((ROOT / "templates" / f"{name}.md").read_text(),
                                      json.loads(values_file.read_text()))
                self.assertEqual(missing, [])
                self.assertNotIn("## How to use", out)
                self.assertNotIn("## Before you hand back", out)

    def test_every_artifact_template_has_an_example(self):
        for n in ["research-paper", "create-prompt", "implementation-plan"]:
            self.assertTrue((EXAMPLES / f"{n}.values.json").exists(), n)


if __name__ == "__main__":
    unittest.main(verbosity=2)
