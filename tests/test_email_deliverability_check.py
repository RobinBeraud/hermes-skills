import importlib.util
from pathlib import Path
import unittest


SCRIPT_PATH = (
    Path(__file__).resolve().parents[1]
    / "email"
    / "email-deliverability-check"
    / "scripts"
    / "check_deliverability.py"
)

spec = importlib.util.spec_from_file_location("check_deliverability", SCRIPT_PATH)
assert spec is not None and spec.loader is not None
check_deliverability = importlib.util.module_from_spec(spec)
spec.loader.exec_module(check_deliverability)


class TestEmailDeliverabilityCheck(unittest.TestCase):
    def test_strong_spf_dmarc_and_dkim_pass(self) -> None:
        records = {
            "example.com": ["v=spf1 include:_spf.example.com -all"],
            "_dmarc.example.com": ["v=DMARC1; p=reject; rua=mailto:dmarc@example.com"],
            "google._domainkey.example.com": ["v=DKIM1; k=rsa; p=MIIBIjANBgkqhkiG9w0BAQEFAAOCAQ8A"],
        }
        result = check_deliverability.audit_domain(
            "example.com",
            selector="google",
            lookup=lambda name: records.get(name, []),
        )
        self.assertTrue(result["ok"])
        self.assertEqual(result["spf"]["status"], "pass")
        self.assertEqual(result["dmarc"]["status"], "pass")
        self.assertEqual(result["dmarc"]["policy"], "reject")
        self.assertEqual(result["dkim"]["status"], "pass")

    def test_weak_spf_plus_all_and_dmarc_p_none_flagged(self) -> None:
        records = {
            "weak.example": ["v=spf1 include:_spf.weak.example +all"],
            "_dmarc.weak.example": ["v=DMARC1; p=none; rua=mailto:dmarc@weak.example"],
        }
        result = check_deliverability.audit_domain(
            "weak.example",
            lookup=lambda name: records.get(name, []),
        )
        self.assertFalse(result["ok"])
        self.assertFalse(result["spf"]["ok"])
        self.assertTrue(any("+all" in issue for issue in result["spf"]["issues"]))
        self.assertTrue(len(result["spf"]["suggestions"]) > 0)
        self.assertFalse(result["dmarc"]["ok"])
        self.assertEqual(result["dmarc"]["policy"], "none")
        self.assertTrue(any("p=none" in issue for issue in result["dmarc"]["issues"]))
        self.assertTrue(
            any("p=quarantine" in s or "p=reject" in s for s in result["dmarc"]["suggestions"])
        )

    def test_missing_records_reported_with_suggestions(self) -> None:
        result = check_deliverability.audit_domain(
            "missing.example",
            selector="default",
            lookup=lambda _name: [],
        )
        self.assertFalse(result["ok"])
        self.assertEqual(result["spf"]["status"], "missing")
        self.assertTrue(len(result["spf"]["suggestions"]) > 0)
        self.assertEqual(result["dmarc"]["status"], "missing")
        self.assertTrue(len(result["dmarc"]["suggestions"]) > 0)
        self.assertEqual(result["dkim"]["status"], "missing")
        self.assertTrue(len(result["dkim"]["suggestions"]) > 0)


if __name__ == "__main__":
    unittest.main()
