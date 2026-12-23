"""Offline tests for the original C converter and updated Python logic."""
import io
import json
from decimal import Decimal
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from urllib.error import URLError

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "python"))
from converter import RateClient, RateError, convert_amount, parse_amount
from history import History, make_activity_figure


def make_payload(**overrides):
    return {
        "result": "success", "base_code": "USD",
        "time_last_update_unix": 1700000000,
        "time_next_update_unix": 1700086400,
        "rates": {"USD": 1, "INR": 83, "EUR": 0.92},
        **overrides,
    }


class PythonConverterTests(unittest.TestCase):
    def test_demo_conversion(self):
        result, rate, date = convert_amount("100", "USD", "INR", RateClient(), True)
        self.assertEqual(result, Decimal("8300.00"))
        self.assertEqual(rate, Decimal("83"))
        self.assertIn("demo", date)

    def test_reverse_conversion(self):
        self.assertEqual(convert_amount("830", "INR", "USD", RateClient(), True)[0],
                         Decimal("10.00"))

    def test_same_currency(self):
        def no_network(*args, **kwargs):
            self.fail("Same-currency conversion must not call the API")
        self.assertEqual(convert_amount("2.345", "GBP", "GBP", RateClient(no_network))[0],
                         Decimal("2.35"))

    def test_zero(self):
        self.assertEqual(convert_amount("0", "EUR", "INR", RateClient(), True)[0],
                         Decimal("0.00"))

    def test_invalid_amounts(self):
        for value in ["", "abc", "-1", "NaN", "Infinity", "1000000000001"]:
            with self.subTest(value=value):
                with self.assertRaises(ValueError):
                    parse_amount(value)

    def test_invalid_currency(self):
        with self.assertRaises(ValueError):
            convert_amount(1, "XYZ", "INR", RateClient(), True)

    def test_api_and_cache(self):
        calls = []
        def fake_open(url, timeout):
            calls.append((url, timeout))
            return io.StringIO(json.dumps(make_payload()))
        client = RateClient(fake_open, clock=lambda: 1700000100)
        result, rate, stamp = convert_amount(100, "USD", "INR", client)
        self.assertEqual(result, Decimal("8300.00"))
        self.assertEqual(rate, Decimal("83"))
        self.assertIn("Published", stamp)
        self.assertEqual(convert_amount(100, "USD", "EUR", client)[0], Decimal("92.00"))
        self.assertEqual(calls, [("https://open.er-api.com/v6/latest/USD", 8)])

    def test_expired_cache(self):
        now = [1700000100]
        calls = []
        def fake_open(url, timeout):
            calls.append(url)
            return io.StringIO(json.dumps(make_payload()))
        client = RateClient(fake_open, clock=lambda: now[0])
        client.get_rate("USD", "INR")
        now[0] = 1700086500
        client.get_rate("USD", "INR")
        self.assertEqual(len(calls), 2)

    def test_api_error(self):
        def unavailable(*args, **kwargs):
            raise URLError("offline")
        with self.assertRaises(RateError):
            convert_amount(1, "USD", "INR", RateClient(unavailable))

    def test_bad_api_response(self):
        for payload in [make_payload(result="error"), make_payload(rates={}),
                        make_payload(rates={"INR": -1}), make_payload(base_code="EUR")]:
            with self.subTest(payload=payload):
                client = RateClient(lambda *args, **kw: io.StringIO(json.dumps(payload)),
                                    clock=lambda: 1700000100)
                with self.assertRaises(RateError):
                    client.get_rate("USD", "INR")

    def test_history_export_and_counts(self):
        history = History()
        self.assertTrue(history.pair_counts().empty)
        for source, target in [("USD", "INR"), ("USD", "INR"), ("INR", "USD")]:
            history.add(**{"Time": "sample", "Amount": "100", "From": source,
                           "To": target, "Result": "demo", "Rate": "sample",
                           "Mode": "Demo", "Rate date": "Fixed demo rates"})
        self.assertEqual(history.pair_counts().to_dict(), {"USD → INR": 2, "INR → USD": 1})
        with tempfile.TemporaryDirectory() as temp:
            path = Path(temp) / "history.csv"
            history.export(path)
            self.assertEqual(len(path.read_text().splitlines()), 4)

    def test_graph_render(self):
        import pandas as pd
        from matplotlib.backends.backend_agg import FigureCanvasAgg
        figure = make_activity_figure(pd.Series([2, 1], index=["USD → INR", "INR → USD"]))
        FigureCanvasAgg(figure).draw()
        self.assertEqual([bar.get_height() for bar in figure.axes[0].patches], [2, 1])

    def test_gui_import_is_headless_safe(self):
        from app import CurrencyApp
        self.assertTrue(callable(CurrencyApp))


class CConverterTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.temp = tempfile.TemporaryDirectory()
        cls.addClassCleanup(cls.temp.cleanup)
        cls.executable = Path(cls.temp.name) / "converter"
        subprocess.run(["gcc", "-std=c11", "-Wall", "-Wextra", "-Wpedantic", "-Werror",
                        str(ROOT / "c" / "currency_converter.c"), "-o", str(cls.executable)],
                       check=True, capture_output=True, text=True)

    def run_input(self, user_input):
        result = subprocess.run([str(self.executable)], input=user_input,
                                capture_output=True, text=True, timeout=3)
        self.assertEqual(result.returncode, 0)
        return result.stdout

    def test_all_original_examples(self):
        out = self.run_input("1\n100\n2\n50\n3\n830\n4\n")
        for expected in ["100.00 USD is equal to 8300.00 INR",
                         "50.00 EUR is equal to 4500.00 INR",
                         "830.00 INR is equal to 10.00 USD"]:
            self.assertIn(expected, out)

    def test_invalid_choice(self):
        out = self.run_input("abc\n9\n1junk\n4\n")
        self.assertEqual(out.count("Invalid choice."), 3)

    def test_invalid_amount(self):
        out = self.run_input("1\nabc\n1\nnan\n1\n-5\n1\ninf\n1\n100junk\n4\n")
        self.assertEqual(out.count("Invalid amount."), 5)

    def test_eof(self):
        self.assertIn("Goodbye!", self.run_input(""))
        self.assertIn("Goodbye!", self.run_input("1\n"))

    def test_overlong_input(self):
        out = self.run_input("9" * 200 + "\n4\n")
        self.assertIn("Invalid choice.", out)
        self.assertIn("Goodbye!", out)


if __name__ == "__main__":
    unittest.main()
