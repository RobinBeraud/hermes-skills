#!/usr/bin/env python3
"""Read-only DNS TXT audit for SPF, DMARC, and DKIM email deliverability."""

from __future__ import annotations

import argparse
import json
import shutil
import subprocess
import sys


def _clean_txt_line(line: str) -> str:
    line = line.strip()
    if not line:
        return ""
    if '"' in line:
        parts = []
        in_quotes = False
        current = []
        for ch in line:
            if ch == '"':
                if in_quotes:
                    parts.append("".join(current))
                    current = []
                in_quotes = not in_quotes
            elif in_quotes:
                current.append(ch)
        if parts:
            return "".join(parts)
    return line.strip('"')


def lookup_txt(name: str) -> list[str]:
    """Perform a read-only DNS TXT lookup using dig or nslookup."""
    dig_path = shutil.which("dig")
    if dig_path:
        proc = subprocess.run(
            [dig_path, "+short", "TXT", name],
            capture_output=True,
            text=True,
            timeout=10,
            check=False,
        )
        records = []
        for line in proc.stdout.splitlines():
            cleaned = _clean_txt_line(line)
            if cleaned:
                records.append(cleaned)
        return records

    nslookup_path = shutil.which("nslookup")
    if nslookup_path:
        proc = subprocess.run(
            [nslookup_path, "-type=txt", name],
            capture_output=True,
            text=True,
            timeout=10,
            check=False,
        )
        records = []
        for line in proc.stdout.splitlines():
            if "text =" in line:
                _, value = line.split("text =", 1)
                cleaned = _clean_txt_line(value)
                if cleaned:
                    records.append(cleaned)
        return records

    raise RuntimeError("Neither 'dig' nor 'nslookup' is available on PATH.")


def analyze_spf(records: list[str]) -> dict:
    """Analyze SPF TXT records for presence, uniqueness, and all-mechanism strength."""
    spf_records = [r.strip() for r in records if r.strip().lower().startswith("v=spf1")]
    issues: list[str] = []
    suggestions: list[str] = []

    if not spf_records:
        issues.append("Missing SPF record (no TXT record starting with v=spf1).")
        suggestions.append("Add a TXT record such as: v=spf1 include:<provider> ~all")
        return {
            "status": "missing",
            "ok": False,
            "records": [],
            "issues": issues,
            "suggestions": suggestions,
        }

    if len(spf_records) > 1:
        issues.append(f"Multiple SPF records found ({len(spf_records)}); RFC 7208 allows only one.")
        suggestions.append("Merge all authorized senders into a single v=spf1 TXT record.")

    primary = spf_records[0]
    tokens = primary.lower().split()

    if "+all" in tokens:
        issues.append("SPF record uses '+all', which allows any server to send mail (permissive).")
        suggestions.append("Replace '+all' with '~all' (softfail) or '-all' (hardfail).")
    elif "-all" not in tokens and "~all" not in tokens:
        issues.append("SPF record is missing '~all' or '-all' enforcement mechanism.")
        suggestions.append("End your SPF record with '~all' or '-all' to restrict unauthorized senders.")

    ok = len(issues) == 0
    return {
        "status": "pass" if ok else "fail",
        "ok": ok,
        "records": spf_records,
        "issues": issues,
        "suggestions": suggestions,
    }


def _parse_tag_value(record: str) -> dict[str, str]:
    tags: dict[str, str] = {}
    for part in record.split(";"):
        part = part.strip()
        if "=" in part:
            k, v = part.split("=", 1)
            tags[k.strip().lower()] = v.strip()
    return tags


def analyze_dmarc(records: list[str]) -> dict:
    """Analyze DMARC TXT records on _dmarc.<domain>."""
    dmarc_records = [r.strip() for r in records if r.strip().lower().startswith("v=dmarc1")]
    issues: list[str] = []
    suggestions: list[str] = []

    if not dmarc_records:
        issues.append("Missing DMARC record (no TXT record starting with v=DMARC1).")
        suggestions.append(
            "Add a _dmarc TXT record such as: v=DMARC1; p=quarantine; rua=mailto:dmarc@<domain>"
        )
        return {
            "status": "missing",
            "ok": False,
            "records": [],
            "policy": None,
            "issues": issues,
            "suggestions": suggestions,
        }

    primary = dmarc_records[0]
    tags = _parse_tag_value(primary)
    policy = tags.get("p", "").lower() or None

    if policy is None:
        issues.append("DMARC record is missing required 'p=' policy tag.")
        suggestions.append("Set 'p=quarantine' or 'p=reject' in the DMARC record.")
    elif policy == "none":
        issues.append("DMARC policy is 'p=none' (monitoring only; does not block spoofed mail).")
        suggestions.append("Upgrade DMARC policy from 'p=none' to 'p=quarantine' or 'p=reject'.")
    elif policy not in {"quarantine", "reject"}:
        issues.append(f"Unrecognized DMARC policy 'p={policy}'.")
        suggestions.append("Use 'p=quarantine' or 'p=reject'.")

    ok = len(issues) == 0
    return {
        "status": "pass" if ok else "fail",
        "ok": ok,
        "records": dmarc_records,
        "policy": policy,
        "issues": issues,
        "suggestions": suggestions,
    }


def analyze_dkim(records: list[str], selector: str | None) -> dict:
    """Analyze DKIM TXT records on <selector>._domainkey.<domain> when selector is provided."""
    if not selector:
        return {
            "status": "skipped",
            "ok": True,
            "selector": None,
            "records": [],
            "issues": [],
            "suggestions": [],
        }

    cleaned = [r.strip() for r in records if r.strip()]
    issues: list[str] = []
    suggestions: list[str] = []

    if not cleaned:
        issues.append(f"Missing DKIM TXT record for selector '{selector}'.")
        suggestions.append(
            f"Verify selector '{selector}' or publish a valid v=DKIM1; p=<public_key> TXT record."
        )
        return {
            "status": "missing",
            "ok": False,
            "selector": selector,
            "records": [],
            "issues": issues,
            "suggestions": suggestions,
        }

    dkim_records = [
        r for r in cleaned if "v=dkim1" in r.lower() or "p=" in r.lower()
    ]
    if not dkim_records:
        issues.append(f"TXT record for selector '{selector}' does not look like a DKIM record.")
        suggestions.append("Publish a valid DKIM record with v=DKIM1 and a non-empty p= public key.")
    else:
        tags = _parse_tag_value(dkim_records[0])
        if "p" not in tags or not tags["p"]:
            issues.append(
                f"DKIM record for selector '{selector}' has an empty or missing 'p=' public key (revoked or invalid)."
            )
            suggestions.append("Configure a non-empty base64 public key in the 'p=' tag.")

    ok = len(issues) == 0
    return {
        "status": "pass" if ok else "fail",
        "ok": ok,
        "selector": selector,
        "records": dkim_records,
        "issues": issues,
        "suggestions": suggestions,
    }


def audit_domain(domain: str, selector: str | None = None, lookup=lookup_txt) -> dict:
    """Audit SPF, DMARC, and optional DKIM TXT records for a domain."""
    clean_domain = domain.strip().rstrip(".")
    spf_result = analyze_spf(lookup(clean_domain))
    dmarc_result = analyze_dmarc(lookup(f"_dmarc.{clean_domain}"))

    if selector:
        dkim_records = lookup(f"{selector}._domainkey.{clean_domain}")
    else:
        dkim_records = []
    dkim_result = analyze_dkim(dkim_records, selector)

    overall_ok = spf_result["ok"] and dmarc_result["ok"] and dkim_result["ok"]
    return {
        "domain": clean_domain,
        "selector": selector,
        "ok": overall_ok,
        "spf": spf_result,
        "dmarc": dmarc_result,
        "dkim": dkim_result,
    }


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="Read-only DNS TXT audit for SPF, DMARC, and DKIM deliverability."
    )
    parser.add_argument("domain", help="Domain name to audit (e.g. example.com)")
    parser.add_argument(
        "--selector",
        default=None,
        help="Optional DKIM selector to check at <selector>._domainkey.<domain>",
    )
    parser.add_argument(
        "--json",
        action="store_true",
        dest="as_json",
        help="Output audit results as JSON",
    )
    args = parser.parse_args(argv)

    try:
        result = audit_domain(args.domain, selector=args.selector)
    except Exception as exc:
        if args.as_json:
            print(json.dumps({"error": str(exc)}, indent=2))
        else:
            print(f"Error: {exc}", file=sys.stderr)
        return 2

    if args.as_json:
        print(json.dumps(result, indent=2))
    else:
        print(f"Deliverability audit for {result['domain']}: {'PASS' if result['ok'] else 'ISSUES FOUND'}")
        for section in ("spf", "dmarc", "dkim"):
            data = result[section]
            print(f"  [{section.upper()}] status={data['status']}")
            for issue in data.get("issues", []):
                print(f"    - Issue: {issue}")
            for suggestion in data.get("suggestions", []):
                print(f"    - Suggestion: {suggestion}")

    return 0 if result["ok"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
