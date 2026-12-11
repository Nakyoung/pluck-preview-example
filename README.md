# Storefront metadata preview with Pluck

Check what an agent can read from a public product page before using it in a catalog. This Python 3 starter requests the free URL-to-Markdown preview from [Pluck](https://plucklive.com) and prints the page URL, title, extracted price and currency, and structured-data types as JSON. A null price means that the extractor returned no price. A catalog importer should send that row for review instead of interpreting it as a zero-price item.

## Run

    python3 preview.py https://plucklive.com/pricing

The script uses the Python standard library. The included sample.json is the projected JSON captured by running that command on 2026-12-11. Pass a public HTTPS product URL as the argument to inspect another page. The URL is shared with Pluck, so use public URLs without private query parameters. A failed HTTP response stops the command before it writes a JSON record. The script never requests a wallet or follows a payment challenge.

## Use the MCP server

    claude mcp add --transport http pluck https://plucklive.com/api/mcp

See the [agent guide](https://plucklive.com/agents) for the server's tool catalog, preview quotas and pricing. The Python example runs independently of this optional MCP configuration.

Built as an open-source example for a Pluck Taskmarket bounty.
