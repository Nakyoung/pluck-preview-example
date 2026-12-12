"""Compare a Pluck preview on stdin with a catalog price. No network calls."""
import argparse
from decimal import Decimal
import json
import re
import sys


def amount(value):
    # Do not guess whether a comma means thousands or a decimal point.
    if re.fullmatch(r"[0-9]+(?:\.[0-9]+)?", str(value)):
        return Decimal(str(value))
    return None


def check(page, currency, expected):
    types = page.get("jsonLdTypes")
    if not isinstance(types, list) or not any(t in types for t in ("Product", "ProductGroup")):
        return "no product metadata"
    observed = amount(page.get("price"))
    if observed is None:
        return "missing or ambiguous price"
    if currency != page.get("currency"):
        return "currency missing or different"
    if observed != expected:
        return "price changed"
    return None


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("currency", help="Expected three-letter currency code, e.g. CAD")
    parser.add_argument("price", help="Expected price, e.g. 385.00")
    args = parser.parse_args()
    expected = amount(args.price)
    if not re.fullmatch("[A-Z]{3}", args.currency) or expected is None:
        parser.error("Use an uppercase currency code and a nonnegative decimal price.")
    try:
        page = json.load(sys.stdin, parse_float=Decimal, parse_constant=lambda _: None)
    except ValueError:
        parser.error("Expected one JSON preview on stdin. Check the preview command.")
    if not isinstance(page, dict) or not isinstance(page.get("url"), str) or not page["url"]:
        parser.error("Expected a preview with a URL.")
    reason = check(page, args.currency, expected)
    result = {"status": "review" if reason else "match", "reason": reason,
              "url": page["url"], "expected": [args.currency, args.price],
              "observed": [page.get("currency"), page.get("price")]}
    print(json.dumps(result, default=str, allow_nan=False))
    return 1 if reason else 0


if __name__ == "__main__":
    sys.exit(main())
