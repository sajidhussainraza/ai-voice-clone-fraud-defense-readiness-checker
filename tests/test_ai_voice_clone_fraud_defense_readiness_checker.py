import json
import subprocess
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from ai_voice_clone_fraud_defense_readiness_checker import (  # noqa: E402
    CONTROLS, TOTAL_WEIGHT, audit, grade, normalise, render_csv, render_text,
)

ALL_IDS = [c[0] for c in CONTROLS]


def run_cli(*args):
    return subprocess.run(
        [sys.executable, str(ROOT / "ai_voice_clone_fraud_defense_readiness_checker.py"), *args],
        capture_output=True, text=True)


class TestChecker(unittest.TestCase):
    def test_weights_sum_to_100(self):
        self.assertEqual(TOTAL_WEIGHT, 100)

    def test_all_controls_in_place_scores_100_ready(self):
        result = audit({"organization": "T", "controls": {i: True for i in ALL_IDS}})
        self.assertEqual(result["score"], 100.0)
        self.assertEqual(result["grade"], "Ready")
        self.assertEqual(result["priority_fixes"], [])

    def test_no_controls_scores_zero_critical(self):
        result = audit({"controls": {}})
        self.assertEqual(result["score"], 0.0)
        self.assertEqual(result["grade"], "Critical")
        self.assertEqual(len(result["priority_fixes"]), len(CONTROLS))

    def test_partial_earns_half_weight(self):
        result = audit({"controls": {"callback_verification": "partial"}})
        self.assertEqual(result["score"], 7.0)  # half of 14

    def test_priority_fixes_ranked_by_points_lost(self):
        result = audit({"controls": {}})
        lost = [f["points_lost"] for f in result["priority_fixes"]]
        self.assertEqual(lost, sorted(lost, reverse=True))
        self.assertEqual(lost[0], 14)

    def test_unknown_control_rejected(self):
        with self.assertRaisesRegex(ValueError, "Unknown control"):
            audit({"controls": {"not_a_control": True}})

    def test_invalid_value_rejected(self):
        with self.assertRaisesRegex(ValueError, "Invalid control value"):
            normalise("yes")

    def test_grade_bands(self):
        self.assertEqual(grade(85), "Ready")
        self.assertEqual(grade(65), "Mostly ready")
        self.assertEqual(grade(40), "Exposed")
        self.assertEqual(grade(39.9), "Critical")

    def test_category_percents(self):
        result = audit({"controls": {i: True for i in ALL_IDS}})
        self.assertTrue(all(c["percent"] == 100.0 for c in result["categories"].values()))

    def test_renderers_include_score_and_rows(self):
        result = audit({"organization": "T", "controls": {}})
        self.assertIn("0.0/100 (Critical)", render_text(result))
        self.assertEqual(render_csv(result).count("\n"), len(CONTROLS) + 1)

    def test_cli_text_and_fail_below_gate(self):
        sample = ROOT / "examples" / "sample-critical.json"
        ok = run_cli(str(sample))
        self.assertEqual(ok.returncode, 0)
        self.assertIn("Critical", ok.stdout)
        gated = run_cli(str(sample), "--fail-below", "65")
        self.assertEqual(gated.returncode, 1)

    def test_cli_json_output_parses(self):
        proc = run_cli(str(ROOT / "examples" / "sample-hardened.json"), "--format", "json")
        self.assertEqual(proc.returncode, 0)
        self.assertEqual(json.loads(proc.stdout)["score"], 100.0)

    def test_cli_missing_file_exit_2(self):
        self.assertEqual(run_cli(str(ROOT / "nope.json")).returncode, 2)


if __name__ == "__main__":
    unittest.main()
