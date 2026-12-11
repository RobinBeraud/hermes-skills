#!/usr/bin/env python3
"""Find time-sensitive wording in old posts (stdlib only).

Usage:
  outdated_refs.py PATH [PATH ...] [--year 2026] [--json]
  outdated_refs.py --selftest
PATH can be a file or a folder (.md, .txt, .html are scanned).
"""
import argparse, datetime, json, os, re, sys

RELATIVE = [
    r"this (?:year|month|week|quarter|season|summer|winter|spring|autumn|fall)",
    r"last (?:year|month|week|quarter|season)",
    r"next (?:year|month|week|quarter|season)",
    r"(?:right )?now", r"currently", r"at the moment", r"these days", r"nowadays",
    r"recently", r"lately", r"just (?:launched|released|announced|started)",
    r"(?:brand[- ])?new", r"latest", r"upcoming", r"coming soon", r"soon",
    r"to date", r"so far", r"as of (?:today|now)", r"today",
    r"(?:is|are) (?:still )?(?:free|in beta)", r"(?:is|are) trending",
]
REL_RE = re.compile(r"\b(" + "|".join(RELATIVE) + r")\b", re.I)
YEAR_RE = re.compile(r"\b(19[89]\d|20\d{2})\b")
VERSION_RE = re.compile(r"\b(?:v|version\s+)\d+(?:\.\d+)+\b", re.I)
PRICE_RE = re.compile(r"(?:[$€£]\s?\d[\d,.]*|\b\d[\d,.]*\s?(?:USD|EUR|GBP|dollars|euros)\b)", re.I)
EXTS = (".md", ".txt", ".html", ".htm")

def scan_text(text, current_year):
    findings = []
    for n, line in enumerate(text.splitlines(), 1):
        for m in YEAR_RE.finditer(line):
            y = int(m.group(1))
            if y < current_year:
                findings.append((n, "old-year", m.group(0), line.strip()))
            elif y > current_year:
                findings.append((n, "future-year", m.group(0), line.strip()))
        for m in REL_RE.finditer(line):
            findings.append((n, "relative-time", m.group(0), line.strip()))
        for m in VERSION_RE.finditer(line):
            findings.append((n, "version", m.group(0), line.strip()))
        for m in PRICE_RE.finditer(line):
            findings.append((n, "price", m.group(0).strip(), line.strip()))
    return findings

def files_from(paths):
    for p in paths:
        if os.path.isdir(p):
            for root, _, names in os.walk(p):
                for f in sorted(names):
                    if f.lower().endswith(EXTS):
                        yield os.path.join(root, f)
        elif os.path.isfile(p):
            yield p

def run(paths, year, as_json):
    report = []
    for f in files_from(paths):
        try:
            text = open(f, encoding="utf-8", errors="replace").read()
        except OSError as e:
            print(f"skip {f}: {e}", file=sys.stderr); continue
        fs = scan_text(text, year)
        report.append({"file": f, "count": len(fs),
                       "findings": [dict(line=a, kind=b, match=c, context=d[:160]) for a, b, c, d in fs]})
    report.sort(key=lambda r: -r["count"])
    if as_json:
        print(json.dumps(report, indent=2, ensure_ascii=False)); return report
    if not report:
        print("No readable files found."); return report
    for r in report:
        print(f"\n== {r['file']} ({r['count']} flags)")
        for x in r["findings"]:
            print(f"  line {x['line']:>3} [{x['kind']}] \"{x['match']}\" -> {x['context']}")
    print(f"\nScanned {len(report)} file(s); {sum(r['count'] for r in report)} flag(s). Reference year: {year}.")
    return report

def selftest():
    sample = ("Last year (2022) we tested v2.3.1 of the app.\n"
              "It currently costs $19 per month and is coming soon to Android.\n"
              "Evergreen sentence with nothing risky.\n"
              "Our 2026 plan is next year's goal.\n")
    f = scan_text(sample, 2026)
    kinds = {(k, m.lower()) for _, k, m, _ in f}
    expected = {("relative-time", "last year"), ("old-year", "2022"), ("version", "v2.3.1"),
                ("relative-time", "currently"), ("price", "$19"), ("relative-time", "coming soon"),
                ("relative-time", "next year")}
    missing = expected - kinds
    assert not missing, f"missing: {missing}"
    assert not any(n == 3 for n, *_ in f), "clean line flagged"
    assert not any(m == "2026" for _, _, m, _ in f), "current year flagged"
    print("selftest OK")

if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("paths", nargs="*")
    ap.add_argument("--year", type=int, default=datetime.date.today().year)
    ap.add_argument("--json", action="store_true")
    ap.add_argument("--selftest", action="store_true")
    a = ap.parse_args()
    if a.selftest: selftest()
    elif not a.paths: ap.error("give at least one file or folder")
    else: run(a.paths, a.year, a.json)
