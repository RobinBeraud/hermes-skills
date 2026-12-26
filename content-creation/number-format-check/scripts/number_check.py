#!/usr/bin/env python3
"""Find inconsistent number, date, time, money and percent formats in a draft.

Usage:
  number_check.py DRAFT.md [--json] [--ignore TEXT ...]
  number_check.py -            (read standard input)
  number_check.py --selftest
Plain text or Markdown. Standard library only, no network. It reports; it never edits.
"""
import argparse, json, re, sys
from collections import OrderedDict

MONTHS = (r"January|February|March|April|May|June|July|August|September|October|November|December|"
          r"Jan|Feb|Mar|Apr|Jun|Jul|Aug|Sept|Sep|Oct|Nov|Dec")

HINTS = {
    "thousands": "Pick one way to group big numbers (1,500 or 1500 or 1 500) and use it everywhere.",
    "decimal": "Pick one decimal mark. A dot and a comma in the same text confuse readers.",
    "percent": "Pick one way to write percentages: 50%, 50 %, 50 percent.",
    "currency": "Pick one way to write each currency: symbol before, symbol after, code or word.",
    "date-order": "Numeric dates mix day-first and month-first. Write the month as a word to be safe.",
    "ambiguous-date": "A date like 03/04/2026 can be read two ways. Spell the month or use 2026-04-03.",
    "date-style": "Pick one date style for the whole text (for example 5 March 2026 or March 5, 2026).",
    "time-style": "Pick 12-hour (3 pm) or 24-hour (15:00) times, not both.",
    "ampm-style": "Write am/pm the same way every time (3 pm, 3pm, 3 p.m.).",
    "abbrev": "Pick one way to shorten big numbers (10k, 10K, 10 thousand, 1.2M, 1.2 million).",
    "number-words": "Digits and spelled-out small numbers are mixed. Many style guides spell out one to nine; choose a rule.",
}

URL_RE = re.compile(r"https?://\S+|www\.\S+|[\w.+-]+@[\w-]+\.[\w.-]+")
FENCE_RE = re.compile(r"^\s*(```|~~~)")


def blank(m):
    return " " * len(m.group(0))


def prepare(text):
    """Return list of (lineno, cleaned line). Front matter, code and URLs are blanked."""
    lines = text.split("\n")
    out, in_fence, in_front = [], False, False
    for i, line in enumerate(lines, 1):
        if i == 1 and line.strip() == "---":
            in_front = True
            out.append((i, ""))
            continue
        if in_front:
            if line.strip() in ("---", "..."):
                in_front = False
            out.append((i, ""))
            continue
        if FENCE_RE.match(line):
            in_fence = not in_fence
            out.append((i, ""))
            continue
        if in_fence:
            out.append((i, ""))
            continue
        line = re.sub(r"`[^`]*`", blank, line)
        line = URL_RE.sub(blank, line)
        out.append((i, line))
    return out


class Forms:
    """Collect {form: [(line, snippet), ...]} for one rule."""
    def __init__(self):
        self.d = OrderedDict()

    def add(self, form, line, snippet):
        self.d.setdefault(form, []).append((line, snippet.strip().rstrip(".,")))

    def finding(self, kind, ignore):
        d = OrderedDict((f, [x for x in v if not any(t.lower() in x[1].lower() for t in ignore)])
                        for f, v in self.d.items())
        d = OrderedDict((f, v) for f, v in d.items() if v)
        if len(d) < 2:
            return None
        parts, first = [], None
        for f, v in sorted(d.items(), key=lambda kv: kv[1][0][0]):
            ex = ", ".join('"%s" (line %d)' % (s, l) for l, s in v[:2])
            more = " +%d more" % (len(v) - 2) if len(v) > 2 else ""
            parts.append("%s: %s%s" % (f, ex, more))
            first = v[0][0] if first is None else min(first, v[0][0])
        return {"kind": kind, "line": first, "details": " | ".join(parts)}


def analyze(text, ignore=()):
    ignore = [t for t in ignore if t]
    rows = prepare(text)
    findings = []
    F = {k: Forms() for k in ["thousands", "decimal", "percent", "date-style",
                              "time-style", "ampm-style", "abbrev", "number-words"]}
    cur = {}
    amb = []

    iso = re.compile(r"(?<![\d/.-])\d{4}-(?:0[1-9]|1[0-2])-(?:0[1-9]|[12]\d|3[01])(?!\d)")
    num = re.compile(r"(?<![\d/.-])(\d{1,2})([/.-])(\d{1,2})\2(\d{4}|\d{2})(?![\d/])")
    mfirst = re.compile(r"\b(?:%s)\.?\s+(\d{1,2})(?:st|nd|rd|th)?(?![\d:%%])" % MONTHS)
    dfirst = re.compile(r"\b(\d{1,2})(?:st|nd|rd|th)?\s+(?:of\s+)?(?:%s)\b" % MONTHS)
    ampm = re.compile(r"(?<![\d:])(\d{1,2})(?::[0-5]\d)?(\s?)([AaPp])(\.?)([Mm])(\.?)(?!\w)")
    h24 = re.compile(r"(?<![\d:.])(0\d|1[3-9]|2[0-3]):[0-5]\d(?![\d:])")

    money = [
        ("USD", "symbol before", re.compile(r"(?:US)?\$\s?\d[\d.,]*")),
        ("USD", "symbol after", re.compile(r"\d[\d.,]*\s?\$")),
        ("USD", "code", re.compile(r"\bUSD\s?\d[\d.,]*|\d[\d.,]*\s?USD\b")),
        ("USD", "word", re.compile(r"\d[\d.,]*\s?(?:US )?dollars?\b")),
        ("EUR", "symbol before", re.compile("\u20ac\\s?\\d[\\d.,]*")),
        ("EUR", "symbol after", re.compile("\\d[\\d.,]*\\s?\u20ac")),
        ("EUR", "code", re.compile(r"\bEUR\s?\d[\d.,]*|\d[\d.,]*\s?EUR\b")),
        ("EUR", "word", re.compile(r"\d[\d.,]*\s?euros?\b")),
        ("GBP", "symbol before", re.compile("\u00a3\\s?\\d[\\d.,]*")),
        ("GBP", "code", re.compile(r"\bGBP\s?\d[\d.,]*|\d[\d.,]*\s?GBP\b")),
    ]
    for fam, form, rx in money:
        cur.setdefault(fam, Forms())

    pct = [("50%", re.compile(r"\d[\d.,]*%")), ("50 %", re.compile(r"\d[\d.,]*\s%")),
           ("50 percent", re.compile(r"\d[\d.,]*\s?percent\b", re.I)),
           ("50 per cent", re.compile(r"\d[\d.,]*\s?per cent\b", re.I))]

    thou = [("comma (1,500)", re.compile(r"(?<![\w.,])\d{1,3}(?:,\d{3})+(?![\d]|,\d)")),
            ("dot (1.500.000)", re.compile(r"(?<![\w.,])\d{1,3}(?:\.\d{3}){2,}(?![\d.])")),
            ("space (1 500 000)", re.compile("(?<![\\w.,])\\d{1,3}(?:[\u00a0\u202f\u2009]\\d{3})+(?!\\d)|(?<![\\w.,])\\d{1,3}(?: \\d{3}){2,}(?![\\d])")),
            ("plain (1500)", re.compile(r"(?<![\w.,/:#+-])\d{4,}(?![\w.,]?\d)(?!-)(?![\w])"))]

    abbr = [("10k", re.compile(r"(?<![\w.])\d+(?:\.\d+)?k\b")), ("10K", re.compile(r"(?<![\w.])\d+(?:\.\d+)?K\b")),
            ("10 thousand", re.compile(r"\b\d+(?:\.\d+)?\s?thousand\b", re.I)),
            ("1.2M", re.compile(r"(?<![\w.])\d+(?:\.\d+)?M\b")),
            ("1.2 million", re.compile(r"\b\d+(?:\.\d+)?\s?million\b", re.I))]

    words = ["two", "three", "four", "five", "six", "seven", "eight", "nine"]
    word_rx = re.compile(r"\b(%s)\b" % "|".join(words))
    digit_rx = re.compile(r"(?<![\w$\u20ac\u00a3%.,:/#+-])([2-9])(?![\w%.,:/-]|\s?(?:%|percent|am|pm|a\.m|p\.m))(?!\d)", re.I)

    date_forms_numeric = Forms()

    for ln, line in rows:
        if not line.strip():
            continue
        # dates
        for m in list(iso.finditer(line)):
            F["date-style"].add("numeric ISO (2026-03-05)", ln, m.group(0))
        line = iso.sub(blank, line)
        for m in list(num.finditer(line)):
            a, sep, b, y = int(m.group(1)), m.group(2), int(m.group(3)), m.group(4)
            if sep != "/" and len(y) != 4:
                continue
            if a > 12 and b <= 12:
                date_forms_numeric.add("day first (25/12/2026)", ln, m.group(0))
            elif b > 12 and a <= 12:
                date_forms_numeric.add("month first (12/25/2026)", ln, m.group(0))
            elif a <= 12 and b <= 12 and a != b:
                amb.append((ln, m.group(0)))
            if a <= 31 and b <= 31:
                F["date-style"].add("numeric with %s" % sep, ln, m.group(0))
        line = num.sub(blank, line)
        for m in mfirst.finditer(line):
            F["date-style"].add("month name first (March 5)", ln, m.group(0))
        line = mfirst.sub(blank, line)
        for m in dfirst.finditer(line):
            F["date-style"].add("day first (5 March)", ln, m.group(0))
        line = dfirst.sub(blank, line)
        # times
        for m in ampm.finditer(line):
            F["time-style"].add("12-hour (3 pm)", ln, m.group(0))
            form = ("spaced" if m.group(2) else "attached") + (", dotted" if m.group(4) else "") + \
                   (", capitals" if m.group(3).isupper() else ", lowercase")
            F["ampm-style"].add(form, ln, m.group(0))
        line = ampm.sub(blank, line)
        for m in h24.finditer(line):
            F["time-style"].add("24-hour (15:00)", ln, m.group(0))
        line = h24.sub(blank, line)
        # money
        for fam, form, rx in money:
            for m in rx.finditer(line):
                cur[fam].add(form, ln, m.group(0))
        # percent
        for form, rx in pct:
            for m in rx.finditer(line):
                F["percent"].add(form, ln, m.group(0))
        # abbreviations
        for form, rx in abbr:
            for m in rx.finditer(line):
                F["abbrev"].add(form, ln, m.group(0))
        line_nb = line
        for form, rx in abbr:
            line_nb = rx.sub(blank, line_nb)
        # thousands separators
        for form, rx in thou:
            for m in rx.finditer(line_nb):
                s = m.group(0)
                if form.startswith("plain"):
                    n = int(s)
                    if 1900 <= n <= 2100 or len(s) > 9:
                        continue
                F["thousands"].add(form, ln, s)
            if not form.startswith("plain"):
                line_nb = rx.sub(blank, line_nb)
        # decimals
        for m in re.finditer(r"(?<![\w.,])\d+\.\d{1,2}(?![\d]|\.\d)", line_nb):
            F["decimal"].add("dot (3.5)", ln, m.group(0))
        for m in re.finditer(r"(?<![\w.,])\d+,\d{1,2}(?![\d]|,\d)", line_nb):
            F["decimal"].add("comma (3,5)", ln, m.group(0))
        # small numbers: skip headings and list markers
        if not line.lstrip().startswith("#"):
            body = re.sub(r"^\s*(?:[-*+]|\d+[.)])\s+", "", line_nb)
            for m in word_rx.finditer(body):
                F["number-words"].add("spelled out", ln, m.group(0))
            for m in digit_rx.finditer(body):
                F["number-words"].add("digit", ln, m.group(0))

    for kind in ["thousands", "decimal", "percent"]:
        f = F[kind].finding(kind, ignore)
        if f:
            findings.append(f)
    for fam, forms in cur.items():
        f = forms.finding("currency", ignore)
        if f:
            f["details"] = fam + " - " + f["details"]
            findings.append(f)
    f = date_forms_numeric.finding("date-order", ignore)
    if f:
        findings.append(f)
    for ln, s in amb:
        if not any(t.lower() in s.lower() for t in ignore):
            findings.append({"kind": "ambiguous-date", "line": ln,
                             "details": '"%s" can be day/month or month/day' % s})
    for kind in ["date-style", "time-style", "ampm-style", "abbrev", "number-words"]:
        f = F[kind].finding(kind, ignore)
        if f:
            findings.append(f)
    findings.sort(key=lambda x: (x["line"], x["kind"]))
    return findings


def render(findings, name):
    out = []
    for f in findings:
        out.append("[%s] line %d: %s" % (f["kind"], f["line"], f["details"]))
    if findings:
        out.append("Hints:")
        for k in OrderedDict((f["kind"], 1) for f in findings):
            out.append("  %s: %s" % (k, HINTS[k]))
        out.append("[FIX] %d inconsistencies found in %s" % (len(findings), name))
    else:
        out.append("[OK] no inconsistent number formats found in %s" % name)
    return "\n".join(out)


BAD = """# Launch notes
We sold 12,500 tickets and 8000 shirts, about 10k fans and 2 million views.
Growth was 4,5 points, then 3.2 points. Conversion hit 50% and later 12 percent.
The sale starts 03/04/2026 and a late offer ends 25/12/2026 or 12/25/2026.
Doors open at 7 pm, the show starts at 20:30, we end at 11PM.
Tickets cost $20 or 15 EUR or 12 euros and the VIP pack costs 30 dollars.
Posted on March 5 and updated 7 April 2026, archived 2026-04-08.
We met three creators and 5 brands.
"""
CLEAN = """---
title: 1 000 000 and 03/04/2026 in front matter
---
# 5 tips for 2026
We sold 12,500 tickets and 8,000 shirts, with 10k fans.
Conversion hit 50% and growth was 3.2 points.
Doors open at 7 pm and the show starts at 9 pm on March 5.
Tickets cost $20 and the VIP pack costs $30.
```
99999 and 12/25/2026 and 25/12/2026 and 20:30
```
See https://example.com/a/12345/03/04/2026 or write alice@example.com. Use `8000` here.
"""


def selftest():
    ok = True

    def check(cond, msg):
        nonlocal ok
        if not cond:
            ok = False
            print("FAIL:", msg)
    bad = analyze(BAD)
    kinds = {f["kind"] for f in bad}
    for k in ["thousands", "decimal", "percent", "currency", "date-order", "ambiguous-date",
              "date-style", "time-style", "ampm-style", "abbrev", "number-words"]:
        check(k in kinds, "missing kind " + k)
    check(not analyze(CLEAN), "clean sample flagged: %s" % analyze(CLEAN))
    ig = analyze(BAD, ignore=["10k", "2 million"])
    check("abbrev" not in {f["kind"] for f in ig}, "--ignore did not remove abbrev")
    th = [f for f in bad if f["kind"] == "thousands"]
    check(th and th[0]["line"] == 2, "thousands should be on line 2")
    am = [f for f in bad if f["kind"] == "ambiguous-date"]
    check(am and am[0]["line"] == 4 and "03/04/2026" in am[0]["details"], "ambiguous date line wrong")
    check(not analyze("Just 1,500 here and 1,500 there, 4 pm and 6 pm."), "same formats flagged")
    check(not analyze("Version 2.10.3 and build 12345-ab, call +33123456789."), "ids flagged")
    print("SELFTEST OK" if ok else "SELFTEST FAILED")
    return 0 if ok else 1


def main():
    ap = argparse.ArgumentParser(description="Check a draft for inconsistent number, date, time, money and percent formats.")
    ap.add_argument("file", nargs="?", help="draft file, or - for standard input")
    ap.add_argument("--json", action="store_true")
    ap.add_argument("--ignore", nargs="*", default=[], help="text snippets to skip")
    ap.add_argument("--selftest", action="store_true")
    a = ap.parse_args()
    if a.selftest:
        sys.exit(selftest())
    if not a.file:
        ap.error("give a file name, - or --selftest")
    text = sys.stdin.read() if a.file == "-" else open(a.file, encoding="utf-8").read()
    res = analyze(text, a.ignore)
    name = "stdin" if a.file == "-" else a.file
    print(json.dumps(res, indent=2) if a.json else render(res, name))
    sys.exit(1 if res else 0)


if __name__ == "__main__":
    main()
