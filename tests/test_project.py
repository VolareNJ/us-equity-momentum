import csv
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from src import data_loader as loader
from src.returns import cumulative_return, daily_returns


class TestReturns(unittest.TestCase):
    def test_up_and_down(self):
        changes = daily_returns([100, 110, 99])
        self.assertIsNone(changes[0])
        self.assertAlmostEqual(changes[1], 0.10)
        self.assertAlmostEqual(changes[2], -0.10)
        self.assertAlmostEqual(cumulative_return(changes), -0.01)

    def test_round_trip(self):
        changes = daily_returns([100, 110, 100])
        self.assertAlmostEqual(changes[2], -10 / 110)
        self.assertAlmostEqual(cumulative_return(changes), 0.0)

    def test_no_previous_price(self):
        self.assertEqual(daily_returns([]), [])
        self.assertEqual(daily_returns([100]), [None])

    def test_bad_prices(self):
        for value in (0, -5, float("nan"), float("inf")):
            with self.subTest(value=value), self.assertRaises(ValueError):
                daily_returns([100, value])


class TestQuotes(unittest.TestCase):
    def setUp(self):
        self.text = loader.SAMPLE.read_text(encoding="utf-8")
        self.rows = loader.parse_quotes(self.text)

    def test_dividend_day(self):
        i = next(i for i, r in enumerate(self.rows) if str(r["Date"]) == "2025-03-21")
        prices = daily_returns([r["Close"] for r in self.rows])
        adjusted = daily_returns([r["Adj Close"] for r in self.rows])
        self.assertAlmostEqual(self.rows[i]["Dividends"], 1.696, places=3)
        self.assertLess(prices[i], 0)
        self.assertGreater(adjusted[i], 0)
        self.assertAlmostEqual(prices[i], 563.98 / 565.49 - 1, places=6)

    def test_reject_missing_duplicate_or_unsorted(self):
        header, first, second = self.text.splitlines()[:3]
        bad_field = first.split(",")
        bad_field[5] = ""
        for lines in ([header, first, first], [header, second, first],
                      [header, ",".join(bad_field), second], [header, first],
                      [header.replace("Adj Close", "NA"), first, second]):
            with self.subTest(lines=lines), self.assertRaises(ValueError):
                loader.parse_quotes("\n".join(lines))

    def test_export_blank_first_return_and_all_dates(self):
        price = daily_returns([r["Close"] for r in self.rows])
        adj = daily_returns([r["Adj Close"] for r in self.rows])
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "returns.csv"
            loader.save_returns(self.rows, price, adj, path)
            with path.open(encoding="utf-8", newline="") as f:
                output = list(csv.DictReader(f))
        self.assertEqual([r["Date"] for r in output], [str(r["Date"]) for r in self.rows])
        self.assertEqual(output[0]["price_return"], "")
        self.assertEqual(output[0]["adjusted_return"], "")
        self.assertAlmostEqual(float(output[-1]["adjusted_return"]), adj[-1])

    def test_refresh_cannot_erase_valid_history(self):
        with tempfile.TemporaryDirectory() as tmp:
            original = Path(tmp) / "history.csv"
            original.write_text(self.text, encoding="utf-8")
            shorter = "\n".join(self.text.splitlines()[:-1])
            with patch.object(loader, "HISTORY", original), patch.object(loader, "download_csv", return_value=shorter):
                with self.assertRaises(ValueError):
                    loader.load_quotes(refresh=True)
            self.assertEqual(original.read_text(encoding="utf-8"), self.text)


if __name__ == "__main__":
    unittest.main()
