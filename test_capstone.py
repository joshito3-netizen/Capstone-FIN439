import calendar
import csv
import io
import json
import math
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory
from datetime import date
from unittest.mock import patch

import portfolio
import revision
import run
from ai_review import evidence, render_selection


class ReplayTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.base = run.evaluate()

    def test_archived_threshold(self):
        self.assertTrue(run.evaluate(self.base["entry"])["eligible"])
        above = math.nextafter(self.base["entry"], math.inf)
        self.assertFalse(run.evaluate(above)["eligible"])

    def test_ai_rejections(self):
        bank = evidence(self.base)
        for fixture in (
            '["freshness","disposition","Buy 50%"]',
            '["freshness","disposition","freshness"]',
            '{"selection":["disposition","freshness","stability"]}',
            "Unstructured recommendation.",
        ):
            with self.subTest(fixture=fixture), self.assertRaises(ValueError):
                render_selection(fixture, bank)
        summary = render_selection('["disposition","freshness","stability"]', bank)
        self.assertIn(self.base["system_disposition"], summary)


class RevisionTests(unittest.TestCase):
    def test_monthly_estimate(self):
        series = {"MSFT": [.01, .02, .03], "SPGM": [.02, .04, .06]}
        estimates = revision.estimate(series, None)
        self.assertAlmostEqual(estimates["expected_returns"]["MSFT"], .24)
        self.assertAlmostEqual(portfolio.covariance_matrix(estimates)["MSFT"]["SPGM"], .0024)

    def test_direct_and_indirect_cap(self):
        assets = revision.ASSETS
        estimates = {
            "expected_returns": dict(zip(assets, [.07, .02, .02, .05, .08])),
            "volatilities": dict(zip(assets, [.10, .30, .30, .10, .02])),
            "correlations": {a: {b: float(a == b) for b in assets} for a in assets},
        }
        cap = .21
        eligible = revision.optimize(estimates, True, .1, cap, .1)
        self.assertGreater(eligible["weights"]["MSFT"], 0)
        self.assertLessEqual(eligible["total_msft"], cap + 1e-12)
        self.assertAlmostEqual(eligible["total_msft"],
                               eligible["weights"]["MSFT"] + eligible["weights"]["SPGM"] * .1)
        blocked = revision.optimize(estimates, False, .1, cap, .1)
        self.assertEqual(blocked["weights"]["MSFT"], 0)

    def test_full_revision_with_synthetic_packet(self):
        cutoff = "2026-12-08"
        with TemporaryDirectory() as directory:
            root = Path(directory)
            model = run.read_data("model_inputs.json")
            model["meta"].update(
                valuation_date=cutoff, evidence_cutoff=cutoff, market_price=190,
                market_price_definition="Unadjusted USD common-share close",
            )
            (root / "issuer.json").write_text(json.dumps(model))
            with (root / "returns.csv").open("w", newline="") as stream:
                rows = csv.writer(stream)
                rows.writerow(["period_end", *revision.ASSETS])
                for offset in range(59):
                    year, month_index = divmod(2022 * 12 + offset, 12)
                    month = month_index + 1
                    period = date(year, month, calendar.monthrange(year, month)[1])
                    values = [0.008 + 0.003 * math.sin(offset * (index + 1))
                              for index in range(5)]
                    rows.writerow([period.isoformat(), *values])
            packet = {
                "cutoff": cutoff, "max_total_msft": .05,
                "spgm": {"cutoff": cutoff, "observation": "2026-12-07",
                         "msft_weight": .0301, "source": "synthetic fixture"},
                "returns": {"cutoff": cutoff, "vintage": cutoff, "file": "returns.csv",
                            "basis": "monthly USD total return, decimal", "source": "synthetic fixture"},
                "issuer": {"cutoff": cutoff, "file": "issuer.json", "source": "synthetic fixture"},
            }
            packet_path = root / "packet.json"
            packet_path.write_text(json.dumps(packet))

            def fake_rate(_cutoff):
                return {"cutoff": cutoff, "observation": "2026-12-07", "percent": 5.01}

            result = revision.evaluate(packet_path, rate_loader=fake_rate)
            self.assertTrue(result["eligible"])
            self.assertTrue(result["rate_review_required"])
            self.assertEqual(set(result["annual_msft_covariance"]), set(revision.ASSETS))
            for result_by_grid in result["windows"].values():
                for window in ("full", "latest_36"):
                    candidate = result_by_grid[window]
                    self.assertTrue(candidate["passes_mandate"])
                    self.assertLessEqual(candidate["total_msft"], .05 + 1e-12)
            packet["returns"]["vintage"] = "2026-12-09"
            packet_path.write_text(json.dumps(packet))
            with self.assertRaises(ValueError):
                revision.evaluate(packet_path, rate_loader=fake_rate)

    def test_alfred_vintage_is_checked(self):
        cutoff = date(2026, 12, 8)
        fixture = b"observation_date,DGS10_20261208\n2026-12-07,5.01\n2026-12-08,.\n"
        with patch("revision.urlopen", return_value=io.BytesIO(fixture)) as request:
            result = revision.alfred_vintage(cutoff)
            self.assertIn("vintage_date=2026-12-08", request.call_args.args[0])
            self.assertEqual(result["observation"], "2026-12-07")
            self.assertEqual(result["percent"], 5.01)
        with patch("revision.urlopen", return_value=io.BytesIO(fixture.replace(b"20261208", b"20261209"))):
            with self.assertRaises(ValueError):
                revision.alfred_vintage(cutoff)


if __name__ == "__main__":
    unittest.main()
