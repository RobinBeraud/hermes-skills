---
name: email-deliverability-check
description: Audit a domain's email deliverability DNS records (SPF, DMARC, and optional DKIM selector) using read-only DNS TXT lookups.
version: 1.0.0
platforms: [linux, macos]
metadata:
  hermes:
    category: email
    requires_toolsets: [terminal]
---

# Email Deliverability Check

Audit a domain's SPF, DMARC, and optional DKIM DNS TXT records to identify missing, duplicate, or weak email authentication configurations. This skill performs read-only DNS TXT lookups only and never sends email.

## When to use

- When checking whether a domain has valid SPF (`v=spf1`), DMARC (`v=DMARC1`), and DKIM (`v=DKIM1`) DNS TXT records configured.
- When diagnosing email deliverability issues, spoofing risks (such as `+all` in SPF or `p=none` in DMARC), or missing authentication policies.
- When verifying DNS changes before or after updating email provider records.

## Requirements

- Python 3 (standard library only; no third-party packages required).
- A DNS lookup CLI tool installed on the system: `dig` (preferred) or `nslookup` (fallback).
- Network access to query public DNS TXT records.

## Usage

Run `scripts/check_deliverability.py` with a target domain, optionally passing `--selector` for DKIM and `--json` for structured output:

```bash
python3 email/email-deliverability-check/scripts/check_deliverability.py example.com
python3 email/email-deliverability-check/scripts/check_deliverability.py example.com --selector google
python3 email/email-deliverability-check/scripts/check_deliverability.py example.com --selector default --json
```

## Limits

- Performs read-only DNS TXT lookups only (`dig +short TXT` / `nslookup -type=txt`); it never sends email, connects to SMTP servers, or modifies DNS records.
- DKIM verification requires knowing the selector (`--selector`), because DKIM selectors cannot be enumerated from DNS alone.
- Does not recursively resolve SPF `include:` chains or count total DNS lookup limits (RFC 7208 10-lookup limit).
