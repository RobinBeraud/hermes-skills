"""Audit HTTP response headers for common security headers."""

from __future__ import annotations

import argparse
from collections.abc import Mapping
import json
import sys
import urllib.parse
import urllib.request

CHECKS: list[tuple[str, str]] = [
    ("Strict-Transport-Security", "max-age=63072000; includeSubDomains; preload"),
    ("Content-Security-Policy", "default-src 'self'"),
    ("X-Content-Type-Options", "nosniff"),
    ("Referrer-Policy", "strict-origin-when-cross-origin"),
    ("Permissions-Policy", "geolocation=(), microphone=(), camera=()"),
]

FRAME_PROTECTION_NAME = "Frame-Protection"
FRAME_PROTECTION_SUGGESTION = "X-Frame-Options: DENY (or CSP frame-ancestors 'none')"


def audit_headers(headers: Mapping[str, str]) -> dict[str, list[dict[str, str]]]:
    """Check HTTP response headers and return present and missing security headers."""
    normalized = {k.lower(): v for k, v in headers.items() if v is not None}
    present: list[dict[str, str]] = []
    missing: list[dict[str, str]] = []

    for name, suggestion in CHECKS:
        value = normalized.get(name.lower(), "").strip()
        if value:
            present.append({"header": name, "value": value})
        else:
            missing.append({"header": name, "suggested": suggestion})

    xfo = normalized.get("x-frame-options", "").strip()
    csp = normalized.get("content-security-policy", "")
    has_frame_ancestors = "frame-ancestors" in csp.lower()

    if xfo:
        present.append({"header": FRAME_PROTECTION_NAME, "value": f"X-Frame-Options: {xfo}"})
    elif has_frame_ancestors:
        present.append({"header": FRAME_PROTECTION_NAME, "value": "CSP frame-ancestors"})
    else:
        missing.append({"header": FRAME_PROTECTION_NAME, "suggested": FRAME_PROTECTION_SUGGESTION})

    return {"present": present, "missing": missing}


def fetch_headers(url: str, timeout: float = 10.0) -> dict[str, str]:
    """Fetch HTTP response headers using a single read-only GET request."""
    parsed = urllib.parse.urlparse(url)
    if parsed.scheme not in ("http", "https"):
        raise ValueError(f"Unsupported URL scheme: {parsed.scheme!r}. Only http and https are allowed.")

    req = urllib.request.Request(url, method="GET")
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        return dict(resp.headers.items())


def render_report(url: str, report: dict[str, list[dict[str, str]]]) -> str:
    """Format an audit report as a human-readable string."""
    lines = [f"Security Headers Report for {url}", ""]
    lines.append(f"Present ({len(report['present'])}):")
    if report["present"]:
        for item in report["present"]:
            lines.append(f"  [OK] {item['header']}: {item['value']}")
    else:
        lines.append("  (none)")

    lines.append("")
    lines.append(f"Missing ({len(report['missing'])}):")
    if report["missing"]:
        for item in report["missing"]:
            lines.append(f"  [MISSING] {item['header']} -> Suggested: {item['suggested']}")
    else:
        lines.append("  (none)")

    return "\n".join(lines)


def main(argv: list[str] | None = None) -> int:
    """CLI entry point."""
    parser = argparse.ArgumentParser(
        description="Audit HTTP response headers for common security headers (single read-only GET)."
    )
    parser.add_argument("url", help="Target http:// or https:// URL to check")
    parser.add_argument("--json", action="store_true", dest="as_json", help="Output report as JSON")
    parser.add_argument("--timeout", type=float, default=10.0, help="Request timeout in seconds (default: 10.0)")
    args = parser.parse_args(argv)

    try:
        headers = fetch_headers(args.url, timeout=args.timeout)
    except Exception as exc:
        print(f"Error fetching {args.url}: {exc}", file=sys.stderr)
        return 1

    report = audit_headers(headers)
    if args.as_json:
        print(json.dumps({"url": args.url, **report}, indent=2))
    else:
        print(render_report(args.url, report))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
