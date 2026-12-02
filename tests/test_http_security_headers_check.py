"""Offline unit tests for security/http-security-headers-check/scripts/check_headers.py."""

from __future__ import annotations

import importlib.util
from pathlib import Path
import unittest

SCRIPT_PATH = (
    Path(__file__).resolve().parent.parent
    / "security"
    / "http-security-headers-check"
    / "scripts"
    / "check_headers.py"
)

SPEC = importlib.util.spec_from_file_location("check_headers", SCRIPT_PATH)
assert SPEC is not None and SPEC.loader is not None
check_headers = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(check_headers)


class TestCheckHeaders(unittest.TestCase):
    def test_all_headers_present_via_csp_frame_ancestors(self) -> None:
        headers = {
            "Strict-Transport-Security": "max-age=63072000; includeSubDomains",
            "Content-Security-Policy": "default-src 'self'; frame-ancestors 'none'",
            "X-Content-Type-Options": "nosniff",
            "Referrer-Policy": "strict-origin-when-cross-origin",
            "Permissions-Policy": "geolocation=()",
        }
        report = check_headers.audit_headers(headers)
        self.assertEqual(len(report["present"]), 6)
        self.assertEqual(report["missing"], [])

    def test_empty_headers_reports_six_gaps_with_suggestions(self) -> None:
        report = check_headers.audit_headers({})
        self.assertEqual(report["present"], [])
        self.assertEqual(len(report["missing"]), 6)
        for gap in report["missing"]:
            self.assertTrue(gap.get("header"))
            self.assertTrue(gap.get("suggested"))

    def test_x_frame_options_satisfies_frame_protection(self) -> None:
        headers = {
            "Strict-Transport-Security": "max-age=31536000",
            "Content-Security-Policy": "default-src 'self'",
            "X-Content-Type-Options": "nosniff",
            "Referrer-Policy": "no-referrer",
            "Permissions-Policy": "camera=()",
            "X-Frame-Options": "DENY",
        }
        report = check_headers.audit_headers(headers)
        self.assertEqual(len(report["present"]), 6)
        self.assertEqual(report["missing"], [])

    def test_fetch_headers_rejects_non_http_scheme(self) -> None:
        for bad_url in ("file:///etc/passwd", "ftp://example.com", "javascript:alert(1)", "example.com"):
            with self.subTest(url=bad_url):
                with self.assertRaises(ValueError):
                    check_headers.fetch_headers(bad_url)


if __name__ == "__main__":
    unittest.main()
