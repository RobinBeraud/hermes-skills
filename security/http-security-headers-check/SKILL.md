---
name: http-security-headers-check
description: Inspect a URL's HTTP response headers for common security headers and report gaps with suggested values.
version: 1.0.0
platforms: [linux, macos]
metadata:
  hermes:
    category: security
    requires_toolsets: [terminal]
---

# HTTP Security Headers Check

Inspects the HTTP response headers of a target URL and reports which common security headers are present or missing, along with suggested header values for any gaps.

> **Authorization Notice:** Only check websites and endpoints that you own or have explicit authorization to test. This tool makes a single read-only `GET` request with no crawling, brute-forcing, or active vulnerability scanning.

## When to use

- You want a quick, non-intrusive check of HTTP security headers on a site you own or are authorized to test.
- You want to verify `Strict-Transport-Security`, `Content-Security-Policy`, `X-Content-Type-Options`, `Referrer-Policy`, `Permissions-Policy`, and frame protection (`X-Frame-Options` or CSP `frame-ancestors`).

## Requirements

- Python 3 (standard library only; no third-party packages required)

## Usage

Run the bundled script against an authorized `http://` or `https://` URL:

```bash
python3 scripts/check_headers.py https://example.com
```

Output JSON instead of a human-readable report, or customize the timeout:

```bash
python3 scripts/check_headers.py https://example.com --json --timeout 15
```

## Limits

- Makes only one read-only `GET` request to the specified URL; performs no crawling, link following beyond `urllib` redirects, or active scanning.
- Only `http` and `https` URL schemes are supported.
- Checks header presence and basic frame-protection directives (`X-Frame-Options` or CSP `frame-ancestors`), not full policy semantics or TLS configuration.
- Only use on systems you own or have explicit permission to test.
