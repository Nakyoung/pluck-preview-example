"""Offline contract tests. No Pluck quota, API key or wallet needed."""
from contextlib import redirect_stderr, redirect_stdout
from decimal import Decimal
from io import BytesIO, StringIO
import json
from pathlib import Path
import unittest
from unittest.mock import patch
from urllib.error import HTTPError
from urllib.parse import parse_qs, urlsplit

from check_price import check
import preview


def sample(name):
    return json.loads(Path(__file__).with_name(name).read_text(encoding="utf-8"))


class PriceReview(unittest.TestCase):
    def test_product_and_plan(self):
        self.assertIsNone(check(sample("product-sample.json"), "CAD", Decimal("385")))
        self.assertEqual(check(sample("sample.json"), "CAD", Decimal("0")),
                         "no product metadata")

    def test_missing_is_not_free(self):
        product = sample("product-sample.json")
        for value in (None, "", "1,200", False, "-1", "NaN", "Infinity"):
            with self.subTest(price=value):
                self.assertEqual(check(dict(product, price=value), "CAD", Decimal(0)),
                                 "missing or ambiguous price")
        self.assertIsNone(check(dict(product, price=0), "CAD", Decimal(0)))

    def test_currency_and_exact_price(self):
        product = sample("product-sample.json")
        self.assertEqual(check(product, "USD", Decimal(385)), "currency missing or different")
        self.assertEqual(check(product, "CAD", Decimal("385.01")), "price changed")


class PluckCalls(unittest.TestCase):
    @patch("preview.urlopen")
    def test_one_encoded_request(self, fetch):
        target = "https://store.example/tea?size=8&color=red"
        page = dict(sample("product-sample.json"), url=target)
        fetch.return_value = BytesIO(json.dumps(page).encode())
        with patch("sys.argv", ["preview.py", target]), redirect_stdout(StringIO()) as output:
            preview.main()
        self.assertEqual(json.loads(output.getvalue()), page)
        fetch.assert_called_once()
        endpoint = urlsplit(fetch.call_args.args[0])
        self.assertEqual((endpoint.netloc, endpoint.path), ("plucklive.com", "/api/v1/url-markdown"))
        self.assertEqual(parse_qs(endpoint.query), {"url": [target]})

    @patch("preview.urlopen")
    def test_quote_stops_without_retry(self, fetch):
        quote = sample("quote-sample.json")
        challenge = {"x402Version": 2, "accepts": [
            {"network": x["network"], "asset": x["asset"], "amount": x["amountBaseUnits"]}
            for x in quote["offers"]]}
        fetch.side_effect = HTTPError("", 402, "Payment Required", {}, BytesIO(json.dumps(challenge).encode()))
        with patch("sys.argv", ["preview.py", "--quote", "https://store.example/tea"]), \
                redirect_stdout(StringIO()) as output:
            preview.main()
        self.assertEqual(json.loads(output.getvalue()), quote)
        fetch.assert_called_once()
        self.assertEqual(urlsplit(fetch.call_args.args[0]).path, "/api/x402/url-markdown")

    @patch("preview.urlopen")
    def test_bad_inputs_stay_local(self, fetch):
        for value in ("http://store.example", "https://user:pass@store.example", "https://["):
            with self.subTest(url=value), patch("sys.argv", ["preview.py", value]), \
                    redirect_stderr(StringIO()), self.assertRaises(SystemExit):
                preview.main()
        fetch.assert_not_called()
