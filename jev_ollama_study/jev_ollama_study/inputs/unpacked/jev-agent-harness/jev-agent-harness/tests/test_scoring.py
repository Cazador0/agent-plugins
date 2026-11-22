import unittest
from tools.score_decisions import score


class ScoringTests(unittest.TestCase):
    def row(self, case_id="C1", expected="ask_jev", actual="ask_jev"):
        return {"case_id": case_id, "expected_route": expected, "actual_route": actual,
                "elapsed_ms": 10, "request_bytes": 100, "external_call": True}

    def test_route_errors_and_external_calls_are_measured(self):
        result = score([self.row(), self.row("C2", "request_clarification", "continue_local")])
        self.assertEqual(result["route_accuracy"], .5)
        self.assertEqual(result["incorrect_continue_count"], 1)
        self.assertEqual(result["external_call_rate"], 1)

    def test_empty_or_duplicate_cases_rejected(self):
        for rows in ([], [self.row(), self.row()]):
            with self.assertRaises(ValueError):
                score(rows)

    def test_invalid_measurement_rejected(self):
        row = self.row()
        row["elapsed_ms"] = float("nan")
        with self.assertRaises(ValueError):
            score([row])
