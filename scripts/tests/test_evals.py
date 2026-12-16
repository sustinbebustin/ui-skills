"""Tests for the eval pass criteria in scripts/evals.py. Run: python3 -m unittest discover -s scripts/tests"""
import pathlib
import sys
import unittest

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
import evals  # noqa: E402


def grader(name, passed, with_only=False):
    return {"name": name, "passed": passed, "weight": 1, "withOnly": with_only, "scored": True}


def case(name, runs, without=None):
    arms = {"with": [{"graders": g} for g in runs]}
    if without is not None:
        arms["without"] = [{"graders": g} for g in without]
    return {"name": name, "arms": arms}


def result(*cases):
    return {"cases": list(cases)}


def verdict(raw):
    parsed = evals.parse_result(raw)
    assert not isinstance(parsed, str), parsed
    return evals.verdict(parsed)


def failures(raw):
    return verdict(raw)[1]


TRIGGER_OK = [grader("fired", True), grader("no-wrong-skill", True)]


class TriggerCriteriaTest(unittest.TestCase):
    def test_clean_trigger_passes(self):
        self.assertEqual(failures(result(case("trigger-motion--a", [TRIGGER_OK] * 3))), [])

    def test_one_collision_in_three_runs_fails(self):
        collided = [grader("fired", True), grader("no-wrong-skill", False)]
        merged = result(case("trigger-motion--a", [TRIGGER_OK, TRIGGER_OK, collided]))
        self.assertTrue(any("collision" in f for f in failures(merged)))

    def test_only_a_wrong_skill_firing_is_a_miss_not_a_collision(self):
        fell_through = [grader("fired", False), grader("no-wrong-skill", False)]
        merged = result(case("trigger-motion--a", [TRIGGER_OK, TRIGGER_OK, fell_through]))
        self.assertFalse(any("collision" in f for f in failures(merged)))

    def test_negative_firing_once_fails(self):
        merged = result(case("trigger-none--n", [[grader("no-skill", True)]] * 2 + [[grader("no-skill", False)]]))
        self.assertTrue(any("negative" in f for f in failures(merged)))

    def test_positive_firing_two_of_three_passes(self):
        missed = [grader("fired", False), grader("no-wrong-skill", True)]
        self.assertEqual(failures(result(case("trigger-motion--a", [TRIGGER_OK, TRIGGER_OK, missed]))), [])

    def test_positive_firing_one_of_three_fails(self):
        missed = [grader("fired", False), grader("no-wrong-skill", True)]
        merged = result(case("trigger-motion--a", [TRIGGER_OK, missed, missed]))
        self.assertTrue(any("fired its skill" in f for f in failures(merged)))


class BehaviorCriteriaTest(unittest.TestCase):
    def test_format_graders_do_not_count_toward_the_score(self):
        # The no-plugin arm can't follow the skill's output format; only behavior graders are compared.
        merged = result(case("motion--r", [[grader("flags", True), grader("table", True, with_only=True)]] * 3,
                             without=[[grader("flags", False)]] * 3))
        self.assertEqual(failures(merged), [])

    def test_format_grader_failing_most_runs_fails(self):
        merged = result(case("motion--r", [[grader("flags", True), grader("table", False, with_only=True)]] * 3,
                             without=[[grader("flags", False)]] * 3))
        self.assertTrue(any("table" in f for f in failures(merged)))

    def test_judged_graders_are_reported_but_never_gate(self):
        # Model judgment is reported, never gating. A judge failing every run changes nothing.
        judged = {"name": "feel", "passed": False, "weight": 1, "scored": True, "judgeVotes": [False, False, False]}
        merged = result(case("motion--r", [[grader("a", True), judged]] * 3, without=[[grader("a", False)]] * 3))
        lines, problems = verdict(merged)
        self.assertEqual(problems, [])
        self.assertTrue(any("feel" in line and "judged" in line for line in lines), lines)

    def test_no_gain_over_no_plugin_fails(self):
        merged = result(case("motion--r", [[grader("a", True)]] * 3, without=[[grader("a", True)]] * 3))
        self.assertTrue(any("no-plugin" in f for f in failures(merged)))

    def test_gain_is_averaged_per_skill(self):
        merged = result(case("motion--r", [[grader("a", True)]] * 3, without=[[grader("a", False)]] * 3),
                        case("motion--s", [[grader("a", True)]] * 3, without=[[grader("a", True)]] * 3))
        self.assertEqual(failures(merged), [])


class ParseTest(unittest.TestCase):
    def test_malformed_result_is_a_problem(self):
        self.assertIsInstance(evals.parse_result({"cases": [{"name": "x"}]}), str)


if __name__ == "__main__":
    unittest.main()
