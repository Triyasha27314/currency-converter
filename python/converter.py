"""Exchange-rate lookup and conversion logic, separate from Tkinter for testing."""
from datetime import datetime, timezone
from decimal import Decimal, InvalidOperation, ROUND_HALF_UP
import json
import time
from urllib.error import HTTPError, URLError
from urllib.request import urlopen

CURRENCIES = ("USD", "EUR", "GBP", "INR")
MAX_AMOUNT = Decimal("1000000000000")
DEMO_INR = {"USD": Decimal("83"), "EUR": Decimal("90"),
            "GBP": Decimal("105"), "INR": Decimal("1")}
API_URL = "https://open.er-api.com/v6/latest/"


class RateError(Exception):
    """The rate provider could not supply a usable rate."""


def parse_amount(value):
    try:
        amount = Decimal(str(value).strip())
    except InvalidOperation as exc:
        raise ValueError("Enter a valid numeric amount.") from exc
    if not amount.is_finite() or not 0 <= amount <= MAX_AMOUNT:
        raise ValueError("Enter a finite amount between 0 and 1 trillion.")
    return amount


def check_currency(code):
    if code not in CURRENCIES:
        raise ValueError("Select a supported currency.")
    return code


class RateClient:
    """Cache a base-currency quote until the provider's next update."""

    def __init__(self, opener=urlopen, clock=time.time):
        self.opener = opener
        self.clock = clock
        self.cache = {}

    def get_rate(self, source, target, demo=False):
        check_currency(source)
        check_currency(target)
        if demo:
            return DEMO_INR[source] / DEMO_INR[target], "Fixed demo rates"
        if source == target:
            return Decimal("1"), "Same currency"
        cached = self.cache.get(source)
        if cached is None or self.clock() >= cached[0]:
            try:
                with self.opener(API_URL + source, timeout=8) as response:
                    payload = json.load(response, parse_float=Decimal)
                if payload["result"] != "success" or payload["base_code"] != source:
                    raise ValueError("Unexpected response")
                updated = datetime.fromtimestamp(
                    payload["time_last_update_unix"], timezone.utc
                ).strftime("%Y-%m-%d %H:%M UTC")
                expiry = float(payload["time_next_update_unix"])
                if expiry <= self.clock():
                    # Avoid repeated requests if a publication is running late.
                    expiry = self.clock() + 300
                rates = payload["rates"]
                if not isinstance(rates, dict):
                    raise ValueError("Invalid rates")
                cached = (expiry, rates, updated)
                self.cache[source] = cached
            except (HTTPError, URLError, OSError, TimeoutError, ValueError,
                    KeyError, TypeError, OverflowError) as exc:
                raise RateError("Rate lookup failed. Check your connection or use demo mode.") from exc
        try:
            rate = Decimal(str(cached[1][target]))
            if not rate.is_finite() or rate <= 0:
                raise ValueError("Invalid rate")
        except (InvalidOperation, KeyError, ValueError, TypeError) as exc:
            raise RateError("The provider did not return a valid exchange rate.") from exc
        return rate, "Published " + cached[2]


def convert_amount(amount, source, target, client, demo=False):
    amount = parse_amount(amount)
    rate, rate_date = client.get_rate(source, target, demo)
    result = (amount * rate).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)
    return result, rate, rate_date
