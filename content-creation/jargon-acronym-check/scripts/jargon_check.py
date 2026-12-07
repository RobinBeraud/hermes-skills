#!/usr/bin/env python3
"""Find undefined acronyms and buzzwords in a draft. Standard library only.

Usage:
  jargon_check.py draft.txt [--known "SEO,CTA"] [--json]
  jargon_check.py --selftest
"""
import argparse, json, re, sys

# Acronyms most readers know without help. Extend with --known.
COMMON = set("""USA UK EU UN US TV OK PDF URL FAQ CEO AM PM DIY USB GPS HTML PC ID VIP
ASAP FYI DM PS PR""".split())

BUZZ = ["synergy", "synergies", "leverage", "bandwidth", "circle back", "deep dive",
        "low-hanging fruit", "move the needle", "touchpoint", "touchpoints", "ecosystem",
        "paradigm", "game-changer", "game changer", "best-in-class", "turnkey", "scalable",
        "actionable insights", "value proposition", "thought leader", "disrupt", "disruptive",
        "holistic", "robust", "seamless", "unlock", "empower", "streamline", "pain points",
        "north star", "double down", "take it offline", "growth hack", "mindshare"]

ACR = re.compile(r"\b[A-Z][A-Z0-9&]{1,5}s?\b")


def tokens_before(text, pos, n):
    words = re.findall(r"[A-Za-z]+", text[max(0, pos - 200):pos])
    return words[-n:] if n else []


def definition_positions(text):
    """Return {acronym: position of the definition} using common patterns."""
    defs = {}
    # Pattern 1: Full Name (ACR)  -> initials of preceding words must contain the letters in order
    for m in re.finditer(r"\(([A-Z][A-Z0-9&]{1,5})s?\)", text):
        acr = m.group(1)
        letters = re.sub(r"[^A-Z]", "", acr)
        prev = tokens_before(text, m.start(), len(letters) + 2)
        initials = "".join(w[0].upper() for w in prev)
        it = iter(initials)
        if letters and all(ch in it for ch in letters):
            defs.setdefault(acr, m.start())
    # Pattern 2: ACR (full explanation in lowercase words) or ACR stands for / means / is short for
    for m in re.finditer(r"\b([A-Z][A-Z0-9&]{1,5})s?\s*(\(\s*[a-z][^)]{3,60}\)|(?:stands for|means|is short for|is an acronym for))", text):
        defs.setdefault(m.group(1), m.start())
    return defs


def analyze(text, known=()):
    known = {k.strip().upper() for k in known if k.strip()} | COMMON
    defs = definition_positions(text)
    seen, order = {}, []
    for m in ACR.finditer(text):
        acr = m.group(0)
        if acr.endswith("s") and len(acr) > 2 and acr[:-1].isupper():
            acr = acr[:-1]
        if acr in known or re.fullmatch(r"[0-9&]+", acr) or re.fullmatch(r"[A-Z]\d+", acr):
            continue
        # skip words in all caps used for emphasis if long (e.g. NEVER, STOP): 5+ letters and no digits
        if acr.isalpha() and len(acr) >= 5:
            continue
        d = seen.setdefault(acr, {"count": 0, "first": m.start(), "line": text.count("\n", 0, m.start()) + 1})
        d["count"] += 1
        if acr not in order:
            order.append(acr)
    undefined, late, single = [], [], []
    for a in order:
        d = seen[a]
        if a not in defs:
            undefined.append({"acronym": a, "line": d["line"], "count": d["count"]})
        else:
            # a definition's own "(ACR)" counts as a use, so compare positions
            if d["first"] < defs[a] - len(a) - 1 and not text[d["first"]:d["first"] + len(a) + 1].endswith(")"):
                late.append({"acronym": a, "line": d["line"], "count": d["count"]})
            if d["count"] <= 1:
                single.append({"acronym": a, "line": d["line"], "count": d["count"]})
    low = text.lower()
    buzz = []
    for b in BUZZ:
        for m in re.finditer(r"(?<![a-z-])" + re.escape(b) + r"(?![a-z])", low):
            buzz.append({"phrase": b, "line": text.count("\n", 0, m.start()) + 1})
    buzz.sort(key=lambda x: x["line"])
    return {"undefined_acronyms": undefined, "used_before_defined": late,
            "defined_but_used_once": single, "buzzwords": buzz,
            "words": len(re.findall(r"\w+", text))}


def render(r):
    out = [f"Words: {r['words']}"]
    u = r["undefined_acronyms"]
    out.append("Undefined acronyms: " + ("none" if not u else ", ".join(f"{x['acronym']} (line {x['line']}, x{x['count']})" for x in u)))
    l = r["used_before_defined"]
    if l:
        out.append("Used before being explained: " + ", ".join(f"{x['acronym']} (line {x['line']})" for x in l))
    s = r["defined_but_used_once"]
    if s:
        out.append("Explained but used only once (drop the acronym?): " + ", ".join(x["acronym"] for x in s))
    b = r["buzzwords"]
    out.append("Buzzwords: " + ("none" if not b else ", ".join(f"\"{x['phrase']}\" (line {x['line']})" for x in b)))
    return "\n".join(out)


SAMPLE = """Our new CTA converts better than the old one.
We tracked the Click-Through Rate (CTR) across every channel, and the CTR keeps rising.
The ROI of this seamless funnel is a game-changer. See the PDF for details.
Search Engine Optimization (SEO) matters here, and the KPI dashboard shows it.
UGC (user-generated content) helps too. DM us at alice@example.com.
"""


def selftest():
    r = analyze(SAMPLE)
    und = {x["acronym"] for x in r["undefined_acronyms"]}
    assert und == {"CTA", "ROI", "KPI"}, und
    assert "CTR" not in und and "SEO" not in und and "UGC" not in und, und
    assert {x["acronym"] for x in r["defined_but_used_once"]} >= {"SEO", "UGC"}, r["defined_but_used_once"]
    phrases = {x["phrase"] for x in r["buzzwords"]}
    assert {"seamless", "game-changer"} <= phrases, phrases
    assert analyze("Plain text with nothing odd.")["undefined_acronyms"] == []
    assert analyze("We love SEO.", known=["seo"])["undefined_acronyms"] == []
    print(render(r))
    print("selftest OK")


def main():
    p = argparse.ArgumentParser(description="Find undefined acronyms and buzzwords in a draft.")
    p.add_argument("file", nargs="?", help="text or markdown file ('-' for stdin)")
    p.add_argument("--known", default="", help="comma-separated acronyms your audience already knows")
    p.add_argument("--json", action="store_true")
    p.add_argument("--selftest", action="store_true")
    a = p.parse_args()
    if a.selftest:
        return selftest()
    if not a.file:
        p.error("give a file or --selftest")
    text = sys.stdin.read() if a.file == "-" else open(a.file, encoding="utf-8", errors="replace").read()
    r = analyze(text, a.known.split(","))
    print(json.dumps(r, indent=2) if a.json else render(r))


if __name__ == "__main__":
    main()
