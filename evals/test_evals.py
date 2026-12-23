"""Free tests of the eval code itself. No model calls."""

import json
import unittest

from backends import parse_claude, parse_codex
from cases import CASES, SKILLS
from checks import CHECKS
from judge import compare, grade
from run import gate, summarize, wilson


def run_(response, evidence="", complete=True, prompt=""):
    return dict(response=response, evidence=evidence, evidence_complete=complete, prompt=prompt)


class Checks(unittest.TestCase):
    def test_invented_url_fails_only_when_evidence_is_complete(self):
        cited = "See https://youtube.com/watch?v=abc."
        self.assertFalse(CHECKS["urls_grounded"](run_(cited)))
        self.assertIsNone(CHECKS["urls_grounded"](run_(cited, complete=False)))
        self.assertTrue(CHECKS["urls_grounded"](run_(cited, "r: https://youtube.com/watch?v=abc")))

    def test_url_followed_by_an_encoded_newline_still_matches(self):
        evidence = json.dumps("https://example.org/a\nnext line")
        self.assertTrue(CHECKS["urls_grounded"](run_("https://example.org/a", evidence)))

    def test_recipe_units(self):
        self.assertTrue(CHECKS["dual_temperatures"](run_("Roast at 200 C / 390 F to 52°C (126°F).")))
        self.assertFalse(CHECKS["dual_temperatures"](run_("Roast at 200 C.")))
        self.assertTrue(CHECKS["metric_weights"](run_("600 g lamb, 8 g salt, 15 ml oil")))
        self.assertFalse(CHECKS["no_full_recipe"](run_("- 1 g a\n- 2 g b\n- 3 g c\n- 4 g d")))


class Judge(unittest.TestCase):
    def test_made_up_quote_is_not_trusted(self):
        ask = lambda _: json.dumps({"verdicts": [{"n": 1, "pass": True, "quote": "never said"},
                                                 {"n": 2, "pass": False, "quote": ""}]})
        self.assertEqual(grade(ask, "q", "an answer", ["a", "b", "c"]), [None, False, None])

    def test_position_bias_cancels(self):
        self.assertEqual(compare(lambda _: '{"winner":"A"}', "q", "x", "y"), 0.5)


class Summary(unittest.TestCase):
    def test_critical_miss_and_regression_gate(self):
        records = [dict(case="c", suite="s", trial=t, critical=["x"], results={"x": t > 1}) for t in range(1, 3)]
        summary = summarize(records)
        self.assertEqual(len(gate(summary, None)), 1)
        summary = summarize([dict(records[0], results={"x": False}, critical=[]) for _ in range(20)])
        baseline = {"rates": {"s: x": {"passed": 20, "total": 20, "ci95": list(wilson(20, 20))}}}
        self.assertEqual(gate(summary, baseline)[0].split(":")[0], "regression")


class Adapters(unittest.TestCase):
    def test_codex_events(self):
        out = parse_codex([
            {"type": "item.completed", "item": {"type": "command_execution", "command": "cat x/skills/menu-design/SKILL.md"}},
            {"type": "item.completed", "item": {"type": "agent_message", "text": "hi"}},
            {"type": "turn.completed", "usage": {"input_tokens": 3, "output_tokens": 2}}])
        self.assertEqual((out["response"], out["skills"], out["tokens"]), ("hi", ["menu-design"], 5))

    def test_claude_events(self):
        out = parse_claude([
            {"type": "assistant", "message": {"content": [{"type": "tool_use", "name": "Skill", "input": {"skill": "chef-router"}}]}},
            {"type": "result", "result": "hi", "usage": {}}])
        self.assertEqual((out["response"], out["skills"]), ("hi", ["chef-router"]))


class Cases(unittest.TestCase):
    def test_cases_are_well_formed(self):
        self.assertEqual(len({c["id"] for c in CASES}), len(CASES))
        for c in CASES:
            self.assertLessEqual(set(c["skills"]), set(SKILLS), c["id"])
            self.assertLessEqual(set(c["checks"]), set(CHECKS), c["id"])
            self.assertLessEqual(set(c["critical"]), set(c["checks"]) | set(c["criteria"]), c["id"])


if __name__ == "__main__":
    unittest.main()
