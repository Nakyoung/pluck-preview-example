"""Inspect the product metadata Pluck extracts from a public storefront page."""
import argparse
import json
import sys
from urllib.error import HTTPError, URLError
from urllib.parse import urlencode, urlsplit
from urllib.request import urlopen


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("url", help="Public HTTPS storefront or product URL")
    parser.add_argument("--quote", action="store_true",
                        help="Inspect the paid endpoint's unsigned x402 challenge and stop.")
    args = parser.parse_args()
    try:
        target = urlsplit(args.url)
        valid = (target.scheme == "https" and target.hostname and target.username is None
                 and target.port != 0)
    except ValueError:
        valid = False
    if not valid:
        parser.error("Use a public HTTPS URL without credentials.")
    path = "x402" if args.quote else "v1"
    endpoint = f"https://plucklive.com/api/{path}/url-markdown?" + urlencode({"url": args.url})
    try:
        with urlopen(endpoint, timeout=30) as response:
            page = json.load(response)
    except HTTPError as exc:
        if exc.code == 429:
            sys.exit("Preview limit reached. Try the offline product-sample.json in the README.")
        if args.quote and exc.code == 402:
            try:
                with exc:
                    terms = json.load(exc)
                offers = [{"network": offer["network"], "asset": offer["asset"],
                           "amountBaseUnits": offer["amount"]} for offer in terms["accepts"]]
                if not offers:
                    raise ValueError("empty payment options")
                print(json.dumps({"httpStatus": 402, "x402Version": terms["x402Version"],
                                  "offers": offers}, indent=2))
            except (KeyError, TypeError, ValueError) as err:
                sys.exit(f"Invalid x402 challenge: {err}")
            return
        sys.exit(f"Pluck returned HTTP {exc.code}. Check the URL or preview quota.")
    except (URLError, TimeoutError, ValueError) as exc:
        sys.exit(f"Could not read the preview: {exc}")
    if args.quote:
        sys.exit("No HTTP 402 challenge was returned; no payment was attempted.")
    if not isinstance(page, dict) or not isinstance(page.get("title"), str) or not page.get("url"):
        sys.exit("The preview did not contain page metadata.")
    fields = ("url", "title", "price", "currency", "jsonLdTypes")
    print(json.dumps({key: page.get(key) for key in fields}, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()
