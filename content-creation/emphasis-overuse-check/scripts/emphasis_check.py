#!/usr/bin/env python3
"""Count shouting in a draft: exclamation marks, ALL CAPS words, bold spans, stacked punctuation.

Usage:
  emphasis_check.py DRAFT.md [--allow-caps FILE] [--max-excl N] [--max-caps N] [--max-bold-pct N] [--json]
  emphasis_check.py -            (read standard input)
  emphasis_check.py --selftest
Plain text or Markdown. Standard library only, no network.
Limits are per 100 words (bold: percent of words inside bold spans).
"""
import argparse, json, re, sys

DEFAULT_ALLOW = {
    "USA", "UK", "EU", "UN", "FAQ", "SEO", "CEO", "CTO", "CFO", "API", "URL", "PDF", "HTML",
    "CSS", "AI", "TV", "DIY", "ROI", "KPI", "UGC", "CTA", "USB", "GPS", "NASA", "FBI", "ASAP",
    "PS", "AM", "PM", "OK", "VAT", "ISBN", "SMS", "DM", "DMS", "RSS", "CSV", "JSON", "ID", "HD", "4K",
}


def strip_markup(text):
    """Blank front matter, fenced code, inline code, URLs and hashtags; keep line numbers."""
    lines = text.splitlines()
    start = 0
    if lines and lines[0].strip() == "---":
        for i in range(1, len(lines)):
            if lines[i].strip() == "---":
                start = i + 1
                break
    out, in_code = [], False
    for i, line in enumerate(lines):
        if i < start:
            out.append("")
            continue
        if line.strip().startswith("```"):
            in_code = not in_code
            out.append("")
            continue
        if in_code:
            out.append("")
            continue
        line = re.sub(r"`[^`]*`", " ", line)
        line = re.sub(r"https?://\S+", " ", line)
        line = re.sub(r"(?<!\w)[#@]\w+", " ", line)       # hashtags and mentions
        line = re.sub(r"^\s*#{1,6}\s", "", line)          # heading marker (not a hashtag)
        out.append(line)
    return out


def analyse(text, allow=()):
    allowed = {a.upper() for a in DEFAULT_ALLOW} | {a.upper() for a in allow}
    lines = strip_markup(text)
    res = {"words": 0, "exclamations": [], "caps": [], "bold": [], "stacked": [], "ellipses": [],
           "bold_words": 0, "sentences_with_two": []}
    for n, raw in enumerate(lines, 1):
        res["words"] += len(re.findall(r"[A-Za-z0-9'\u2019-]+", raw))
        for m in re.finditer(r"[!?]{2,}|\?!|!\?", raw):
            res["stacked"].append({"line": n, "text": m.group(0)})
        for m in re.finditer(r"\.{3,}|\u2026", raw):
            res["ellipses"].append({"line": n})
        for m in re.finditer(r"!", raw):
            res["exclamations"].append({"line": n})
        for m in re.finditer(r"\b[A-Z][A-Z'\u2019-]{2,}\b", raw):
            w = m.group(0)
            if w.strip("'\u2019-") in allowed or w in allowed:
                continue
            res["caps"].append({"line": n, "word": w})
        for m in re.finditer(r"(\*\*|__)(?=\S)(.+?)(?<=\S)\1", raw):
            span = m.group(2)
            nw = len(re.findall(r"[A-Za-z0-9'\u2019-]+", span))
            res["bold"].append({"line": n, "text": span, "words": nw})
            res["bold_words"] += nw
        for sent in re.split(r"(?<=[.!?])\s+", raw):
            s = sent.strip()
            if not s:
                continue
            k = len(re.findall(r"!+", s)) + len([w for w in re.findall(r"\b[A-Z][A-Z'\u2019-]{2,}\b", s)
                                    if w not in allowed])
            if k >= 2:
                res["sentences_with_two"].append({"line": n, "sentence": s})
    return res


def render(res, name, max_excl, max_caps, max_bold):
    w = res["words"] or 1
    per = lambda c: 100.0 * c / w
    excl, caps = per(len(res["exclamations"])), per(len(res["caps"]))
    bold = 100.0 * res["bold_words"] / w
    out = [f"{name}: {res['words']} words | {len(res['exclamations'])} exclamation mark(s) ({excl:.1f}/100) | "
           f"{len(res['caps'])} ALL-CAPS word(s) ({caps:.1f}/100) | "
           f"{len(res['bold'])} bold span(s) ({bold:.1f}% of words) | "
           f"{len(res['stacked'])} stacked mark(s) | {len(res['ellipses'])} ellipsis"]
    by_line = {}
    for e in res["exclamations"]:
        by_line.setdefault(e["line"], 0)
        by_line[e["line"]] += 1
    for ln in sorted(by_line):
        out.append(f"[exclamation] line {ln}: {by_line[ln]}")
    for c in res["caps"]:
        out.append(f"[caps] line {c['line']}: {c['word']}")
    for b in res["bold"]:
        t = b["text"] if len(b["text"]) <= 50 else b["text"][:47] + "..."
        out.append(f"[bold] line {b['line']}: \"{t}\" ({b['words']} words)")
    for s in res["stacked"]:
        out.append(f"[stacked] line {s['line']}: {s['text']}")
    for s in res["sentences_with_two"]:
        out.append(f"[LOUD] line {s['line']}: {s['sentence']}")
    flags = []
    if excl > max_excl:
        flags.append(f"exclamation marks {excl:.1f} per 100 words, limit {max_excl}")
    if caps > max_caps:
        flags.append(f"ALL-CAPS words {caps:.1f} per 100 words, limit {max_caps}")
    if bold > max_bold:
        flags.append(f"bold covers {bold:.1f}% of words, limit {max_bold}%")
    for f in flags:
        out.append(f"[FIX] {f}")
    return "\n".join(out), bool(flags)


def selftest():
    bad = ("This is AMAZING!!! You NEED to try it! Really?! Wait for it...\n"
           "**Buy now** and **never look back** today.\n\n```\nSHOUT!!! **x**\n```\n"
           "Use the CTA and read the FAQ. See https://example.com/WOW!! #SALE `CODE`\n")
    r = analyse(bad)
    caps = [c["word"] for c in r["caps"]]
    assert caps == ["AMAZING", "NEED"], caps                 # allowed acronyms, URL, hashtag, code ignored
    assert len(r["exclamations"]) == 5, r["exclamations"]    # 3 + 1 + 1, none from the code block or URL
    assert {s["text"] for s in r["stacked"]} == {"!!!", "?!"}, r["stacked"]
    assert len(r["ellipses"]) == 1
    assert [b["words"] for b in r["bold"]] == [2, 3], r["bold"]
    assert all(x["line"] != 5 for x in r["exclamations"]), "code block must be ignored"
    assert r["sentences_with_two"], r
    txt, bad_flag = render(r, "bad", 1.5, 1.0, 15)
    assert bad_flag and "[FIX]" in txt
    calm = "The recipe takes twenty minutes. Heat the pan, add the oil, then stir. Done."
    c = analyse(calm)
    assert not c["exclamations"] and not c["caps"] and not c["bold"]
    assert render(c, "calm", 1.5, 1.0, 15)[1] is False
    assert [x["word"] for x in analyse("This is WOW.", allow=["wow"])["caps"]] == []
    assert analyse("__Heads up__ now")["bold"][0]["words"] == 2
    assert analyse("Snake_case_name and 2 * 3 * 4 stay quiet.")["bold"] == []
    print("SELFTEST OK")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("file", nargs="?")
    ap.add_argument("--allow-caps", help="file with extra ALL-CAPS words to accept, one per line")
    ap.add_argument("--max-excl", type=float, default=1.5, help="exclamation marks per 100 words (default 1.5)")
    ap.add_argument("--max-caps", type=float, default=1.0, help="ALL-CAPS words per 100 words (default 1.0)")
    ap.add_argument("--max-bold-pct", type=float, default=15.0, help="percent of words in bold (default 15)")
    ap.add_argument("--json", action="store_true")
    ap.add_argument("--selftest", action="store_true")
    a = ap.parse_args()
    if a.selftest:
        selftest()
        return 0
    if not a.file:
        ap.error("give a file name, '-' for stdin, or --selftest")
    text = sys.stdin.read() if a.file == "-" else open(a.file, encoding="utf-8").read()
    allow = []
    if a.allow_caps:
        with open(a.allow_caps, encoding="utf-8") as f:
            allow = [l.strip() for l in f if l.strip() and not l.startswith("#")]
    res = analyse(text, allow)
    if a.json:
        print(json.dumps(res, indent=2))
        w = res["words"] or 1
        bad = (100.0 * len(res["exclamations"]) / w > a.max_excl or 100.0 * len(res["caps"]) / w > a.max_caps
               or 100.0 * res["bold_words"] / w > a.max_bold_pct)
        return 1 if bad else 0
    txt, bad = render(res, "stdin" if a.file == "-" else a.file, a.max_excl, a.max_caps, a.max_bold_pct)
    print(txt)
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
