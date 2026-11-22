import copy
import json
import tempfile
import unittest
from pathlib import Path

from agent_harness.contracts import (ContractError, SCHEMA, digest, load_json, new_story,
                                     render_story, schema_errors, validate_story)
from support import example


class ContractTests(unittest.TestCase):
    def test_example_is_structurally_valid_but_not_confirmation(self):
        self.assertEqual(validate_story(example()), [])
        self.assertNotIn("confirmed", example())

    def test_new_story_is_deliberately_incomplete(self):
        self.assertTrue(validate_story(new_story("STORY-002", "Real work")))

    def test_exactly_four_outcomes_required(self):
        for count in (0, 3, 5):
            story = example()
            story["success_criteria"] = (story["success_criteria"] * 2)[:count]
            self.assertTrue(validate_story(story))

    def test_duplicate_criterion_id_rejected(self):
        story = example()
        story["success_criteria"][1]["id"] = "SC-001"
        self.assertTrue(validate_story(story))

    def test_technology_names_rejected_in_every_sc_field(self):
        for field in ("outcome", "measurement"):
            story = example()
            story["success_criteria"][0][field] += " using Ollama"
            self.assertTrue(any("technology" in x for x in validate_story(story)))
        story = example()
        story["success_criteria"][0]["metric"]["unit"] = "API calls"
        self.assertTrue(validate_story(story))

    def test_named_technology_allowed_in_design_plan(self):
        story = example()
        story["plan"] = ["Use Python and SQLite for the controller."]
        self.assertEqual(validate_story(story), [])

    def test_timeframe_and_numeric_target_required(self):
        story = example()
        story["success_criteria"][0]["timeframe"]["amount"] = 0
        self.assertTrue(validate_story(story))
        story = example()
        story["success_criteria"][0]["metric"]["target"] = "many"
        self.assertTrue(validate_story(story))

    def test_boolean_is_not_a_numeric_target(self):
        story = example()
        story["success_criteria"][0]["metric"]["target"] = True
        self.assertTrue(validate_story(story))

    def test_percentage_range_rejected(self):
        story = example()
        story["success_criteria"][0]["metric"]["target"] = 101
        self.assertTrue(validate_story(story))

    def test_nan_rejected(self):
        story = example()
        story["success_criteria"][0]["metric"]["target"] = float("nan")
        self.assertTrue(validate_story(story))

    def test_duplicate_json_keys_rejected(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "input.json"
            path.write_text('{"confirmed":false,"confirmed":true}')
            with self.assertRaises(ContractError):
                load_json(path)

    def test_question_answers_are_mandatory(self):
        story = example()
        story["question_answers"]["Q16"]["answer"] = ""
        self.assertTrue(validate_story(story))

    def test_no_model_supplied_confirmation_field(self):
        story = example()
        story["confirmed"] = True
        self.assertTrue(validate_story(story))

    def test_both_questions_need_outcome_traceability(self):
        story = example()
        for sc in story["success_criteria"]:
            sc["source_questions"] = ["Q4"]
        self.assertTrue(validate_story(story))

    def test_task_cycle_rejected(self):
        story = example()
        story["tasks"][0]["depends_on"] = ["T003"]
        self.assertTrue(any("cycle" in x for x in validate_story(story)))

    def test_unknown_task_dependency_rejected(self):
        story = example()
        story["tasks"][0]["depends_on"] = ["T999"]
        self.assertTrue(validate_story(story))

    def test_scenario_coverage_required(self):
        story = example()
        story["acceptance_scenarios"][0]["criterion_ids"] = ["SC-002"]
        self.assertTrue(validate_story(story))

    def test_every_scenario_requires_a_task(self):
        story = example()
        for task in story["tasks"]:
            task["scenario_ids"] = ["AC-001"]
        self.assertTrue(validate_story(story))

    def test_render_has_four_numeric_time_bounded_outcomes(self):
        rendered = render_story(example())
        self.assertEqual(rendered.count("### SC-"), 4)
        self.assertEqual(rendered.count("Timeframe: within"), 4)
        self.assertIn("95 percent", rendered)
        self.assertIn("operator", rendered)

    def test_template_revision_required(self):
        story = example()
        story["template_sha256"] = "0" * 64
        self.assertTrue(validate_story(story))

    def test_unknown_fields_rejected(self):
        story = example()
        story["force_transition"] = True
        self.assertTrue(schema_errors(story, SCHEMA))
