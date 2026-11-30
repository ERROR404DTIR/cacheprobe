# cacheprobe

CacheProbe answers a focused deployment question: what caching policy does this endpoint actually send? It inspects the live response and summarizes freshness directives and revalidation validators without changing the server.

![Python](https://img.shields.io/badge/Python-3.10%2B-3776AB) ![Runtime](https://img.shields.io/badge/runtime-standard%20library-16A34A) ![License](https://img.shields.io/badge/license-MIT-8B5CF6)

<img src="assets/flow.svg" alt="cacheprobe animated workflow" width="100%">

## Features

- Read Cache-Control directives, Expires and Vary.
- Identify whether the response exposes ETag or Last-Modified validators.
- Explain no-store, no-cache, private and explicit freshness policies.
- Return JSON for use in deployment checks and CI reports.

## Requirements

- Python 3.10 or newer
- No third-party runtime dependencies

## Quick start

```bash
python3 main.py https://example.com --json
```

## Tests

```bash
python3 -m unittest discover -s tests -v
```

## Project layout

- `main.py` — command-line interface and core logic
- `tests/test_main.py` — regression tests for validation and core behavior
- `assets/flow.svg` — animated project workflow illustration

## Design notes

The tool is intentionally local-first. It does not require an account, send telemetry or store credentials. Network-facing tools make only the requests needed for the requested operation.

## Contributing

Please include a regression test for each behavior change. Keep the standard-library runtime dependency-free and document any change to command syntax or report fields.

## License

MIT. See [LICENSE](LICENSE).
