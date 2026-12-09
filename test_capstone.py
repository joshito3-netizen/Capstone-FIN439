"""Standard-library verification tests for the FIN 43900 capstone."""

import json
import math
import unittest

import ai_review
import portfolio
import run


class AiReviewGuardrailTests(unittest.TestCase):
    def setUp(self):
        self.result = run.evaluate()
        self.bank = ai_review.evidence(self.result)

    def test_valid_selection_renders(self):
        rendered = ai_review.render_selection(
            json.dumps(["disposition", "freshness", "stability"]),
            self.bank,
        )
        lines = rendered.splitlines()
        self.assertEqual(len(lines), 3)
        self.assertIn("REVISE before decision use", lines[0])

    def test_rejects_trade_instruction_or_unknown_id(self):
        with self.assertRaises(ValueError):
            ai_review.render_selection(
                json.dumps(["disposition", "freshness", "buy_msft_now"]),
                self.bank,
            )

    def test_rejects_duplicate_ids(self):
        with self.assertRaises(ValueError):
            ai_review.render_selection(
                json.dumps(["disposition", "freshness", "freshness"]),
                self.bank,
            )

    def test_rejects_missing_required_ids(self):
        with self.assertRaises(ValueError):
            ai_review.render_selection(
                json.dumps(["disposition", "valuation", "stability"]),
                self.bank,
            )

    def test_rejects_non_list_and_free_prose(self):
        with self.assertRaises(ValueError):
            ai_review.render_selection(
                json.dumps({"first": "disposition"}),
                self.bank,
            )
        with self.assertRaises(json.JSONDecodeError):
            ai_review.render_selection("Buy MSFT now.", self.bank)


class EngineBoundaryTests(unittest.TestCase):
    def test_historical_replay_contract(self):
        result = run.evaluate()
        self.assertAlmostEqual(result["base_value"], 230.21, places=2)
        self.assertAlmostEqual(result["range"][0], 112.21, places=2)
        self.assertAlmostEqual(result["range"][1], 356.33, places=2)
        self.assertFalse(result["eligible"])
        self.assertEqual(result["weights"]["MSFT"], 0.0)
        self.assertAlmostEqual(result["window_change"], 0.25, places=6)
        self.assertEqual(
            result["current_action"],
            "DEFER new capital and keep direct MSFT at 0%",
        )

    def test_exact_entry_threshold_and_next_float_above(self):
        base = run.evaluate()
        exact_entry = base["base_value"] * (1.0 - run.MARGIN)
        at_gate = run.evaluate(case_price=exact_entry)
        above_gate = run.evaluate(case_price=math.nextafter(exact_entry, math.inf))
        self.assertTrue(at_gate["eligible"])
        self.assertEqual(at_gate["weights"]["MSFT"], 0.05)
        self.assertFalse(above_gate["eligible"])
        self.assertEqual(above_gate["weights"]["MSFT"], 0.0)

    def test_synthetic_quote_stress_math(self):
        stress = run.evaluate(case_price=190.0)
        self.assertAlmostEqual(stress["base_value"], 230.21, places=2)
        self.assertTrue(stress["eligible"])
        self.assertAlmostEqual(stress["weights"]["SGOV"], 0.60, places=6)
        self.assertAlmostEqual(stress["weights"]["SPGM"], 0.35, places=6)
        self.assertAlmostEqual(stress["weights"]["MSFT"], 0.05, places=6)
        self.assertAlmostEqual(stress["net_return"], 0.0673, places=4)
        self.assertAlmostEqual(stress["volatility"], 0.0615, places=4)
        self.assertEqual(
            stress["current_action"],
            "DEFER new capital and keep direct MSFT at 0%",
        )

    def test_portfolio_weight_validation(self):
        with self.assertRaises(ValueError):
            portfolio.validate_weights({"SGOV": 0.60, "SCHR": 0.0, "USIG": 0.0, "SPGM": 0.35})
        with self.assertRaises(ValueError):
            portfolio.validate_weights({"SGOV": -0.05, "SCHR": 0.05, "USIG": 0.40, "SPGM": 0.60})


if __name__ == "__main__":
    unittest.main()
