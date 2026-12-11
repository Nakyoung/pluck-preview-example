# Storefront metadata preview with Pluck

Check what an agent can read from a public product page before using it in a catalog. This Python 3 starter requests the free URL-to-Markdown preview from [Pluck](https://plucklive.com) and prints the page URL, title, extracted price and currency, and structured-data types as JSON. A null price means that the extractor returned no price. A catalog importer should send that row for review instead of interpreting it as a zero-price item.

## Run

    python3 preview.py https://plucklive.com/pricing

The script uses the Python standard library. The included sample.json is the projected JSON captured by running that command on 2026-12-11. Pass a public HTTPS product URL as the argument to inspect another page. The URL is shared with Pluck, so use public URLs without private query parameters. A failed HTTP response stops the command before it writes a JSON record. The script never requests a wallet or follows a payment challenge.

## Use the MCP server

    claude mcp add --transport http pluck https://plucklive.com/api/mcp

See the [agent guide](https://plucklive.com/agents) for the server's tool catalog, preview quotas and pricing. The Python example runs independently of this optional MCP configuration.

Built as an open-source example for a Pluck Taskmarket bounty.

### Try it in Claude Code

The project-scoped configuration in `.mcp.json` points to the official server. Open Claude Code in this checkout, approve the Pluck server if prompted, then ask:

> Use Pluck's extract_url_markdown tool on https://plucklive.com/pricing. Show the page title, extracted price and JSON-LD types. If no numeric price is returned, mark the price for manual review. Stop if the server asks for payment.

In the live check on December 12, 2026 the tool returned a JSON text block with the same title and schema types as the Python preview. The page describes multiple plans, so an importer cannot pick a plan price from this result alone.

### Inspect the paid route before requesting a budget

    python3 preview.py --quote https://plucklive.com/pricing

This issues an unsigned GET to the corresponding x402 endpoint, reads its HTTP 402 response and stops. No wallet, payment signature, API key or retry is involved. See [quote-sample.json](quote-sample.json) for a live capture. The Base offer in that capture is denominated in USDC: 2,000 of its six-decimal base units equals 0.002 USDC. Check the returned network, asset and amount each time; the quote may change.
