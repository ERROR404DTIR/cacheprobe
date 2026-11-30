#!/usr/bin/env python3
"""Inspect HTTP cache policy and validators for a URL."""
from __future__ import annotations
import argparse
import json
import urllib.error
import urllib.request

def parse_cache_control(value: str) -> dict[str, str | bool]:
    result = {}
    for part in value.split(","):
        item = part.strip()
        if not item:
            continue
        if "=" in item:
            key, val = item.split("=", 1)
            result[key.lower()] = val.strip().strip('"')
        else:
            result[item.lower()] = True
    return result

def analyze(headers) -> dict:
    cache = parse_cache_control(headers.get("Cache-Control", ""))
    findings = []
    if "no-store" in cache:
        findings.append("Response is explicitly non-storable.")
    elif "no-cache" in cache:
        findings.append("A stored response must be revalidated before reuse.")
    elif "max-age" in cache or "s-maxage" in cache:
        findings.append("An explicit freshness lifetime is present.")
    else:
        findings.append("No explicit max-age or s-maxage directive was found.")
    if "private" in cache:
        findings.append("Shared caches should not store this response.")
    if "public" in cache:
        findings.append("The response is marked as cacheable by shared caches.")
    validators = {"ETag": headers.get("ETag"), "Last-Modified": headers.get("Last-Modified")}
    return {"cache_control": cache, "expires": headers.get("Expires"), "vary": headers.get("Vary"),
            "validators": validators, "findings": findings}

def inspect(url: str, timeout: float = 10.0) -> dict:
    if not url.startswith(("http://", "https://")):
        raise ValueError("URL must start with http:// or https://")
    request = urllib.request.Request(url, headers={"User-Agent": "CacheProbe/1.0"}, method="GET")
    try:
        with urllib.request.urlopen(request, timeout=timeout) as response:
            return {"url": url, "status": response.status, "headers": analyze(response.headers)}
    except urllib.error.HTTPError as exc:
        return {"url": url, "status": exc.code, "headers": analyze(exc.headers)}
    except (urllib.error.URLError, TimeoutError, OSError) as exc:
        raise RuntimeError(f"Request failed: {exc}") from exc

def main() -> int:
    parser = argparse.ArgumentParser(description="Review HTTP cache headers.")
    parser.add_argument("url")
    parser.add_argument("--timeout", type=float, default=10)
    parser.add_argument("--json", action="store_true")
    args = parser.parse_args()
    try:
        report = inspect(args.url, args.timeout)
    except (ValueError, RuntimeError) as exc:
        parser.error(str(exc))
    if args.json:
        print(json.dumps(report, indent=2))
    else:
        print(f"HTTP {report['status']} · {report['url']}")
        for finding in report["headers"]["findings"]:
            print(f"- {finding}")
        print("Cache-Control:", report["headers"]["cache_control"] or "(missing)")
        print("ETag:", report["headers"]["validators"]["ETag"] or "(missing)")
        print("Last-Modified:", report["headers"]["validators"]["Last-Modified"] or "(missing)")
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
