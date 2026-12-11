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
    args = parser.parse_args()
    target = urlsplit(args.url)
    if target.scheme != "https" or not target.hostname or target.username or target.password:
        parser.error("Use a public HTTPS URL without credentials.")
    endpoint = "https://plucklive.com/api/v1/url-markdown?" + urlencode({"url": args.url})
    try:
        with urlopen(endpoint, timeout=30) as response:
            page = json.load(response)
    except HTTPError as exc:
        sys.exit(f"Pluck returned HTTP {exc.code}. Check the URL or preview quota.")
    except (URLError, TimeoutError, ValueError) as exc:
        sys.exit(f"Could not read the preview: {exc}")
    if not isinstance(page, dict) or not isinstance(page.get("title"), str) or not page.get("url"):
        sys.exit("The preview did not contain page metadata.")
    fields = ("url", "title", "price", "currency", "jsonLdTypes")
    print(json.dumps({key: page.get(key) for key in fields}, indent=2, ensure_ascii=False))

if __name__ == "__main__":
    main()
