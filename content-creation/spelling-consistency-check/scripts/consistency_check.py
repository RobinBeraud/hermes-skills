#!/usr/bin/env python3
"""Find small inconsistencies in a draft: doubled words, US/UK spelling mix,
the same word written in different ways (email / e-mail, YouTube / Youtube),
mixed Oxford comma style and mixed straight/curly apostrophes.

Usage:
  consistency_check.py DRAFT.md [--json] [--ignore WORD ...]
  consistency_check.py -            (read standard input)
  consistency_check.py --selftest
Plain text or Markdown. Standard library only, no network.
"""
import argparse, json, re, sys
from collections import defaultdict

# (US, UK) pairs. Prefix/suffix variants are matched through the word list below.
US_UK = [
    ("color", "colour"), ("colors", "colours"), ("colored", "coloured"), ("favorite", "favourite"),
    ("favorites", "favourites"), ("flavor", "flavour"), ("humor", "humour"), ("neighbor", "neighbour"),
    ("behavior", "behaviour"), ("honor", "honour"), ("labor", "labour"), ("center", "centre"),
    ("centers", "centres"), ("theater", "theatre"), ("meter", "metre"), ("fiber", "fibre"),
    ("organize", "organise"), ("organized", "organised"), ("organizing", "organising"),
    ("organization", "organisation"), ("realize", "realise"), ("realized", "realised"),
    ("recognize", "recognise"), ("recognized", "recognised"), ("analyze", "analyse"),
    ("analyzed", "analysed"), ("analyzing", "analysing"), ("optimize", "optimise"),
    ("optimized", "optimised"), ("personalize", "personalise"), ("personalized", "personalised"),
    ("customize", "customise"), ("customized", "customised"), ("summarize", "summarise"),
    ("summarized", "summarised"), ("prioritize", "prioritise"), ("monetize", "monetise"),
    ("minimize", "minimise"), ("maximize", "maximise"), ("apologize", "apologise"),
    ("authorize", "authorise"), ("localize", "localise"), ("standardize", "standardise"),
    ("visualize", "visualise"), ("categorize", "categorise"), ("emphasize", "emphasise"),
    ("license", "licence"), ("defense", "defence"), ("offense", "offence"), ("practice", "practise"),
    ("catalog", "catalogue"), ("dialog", "dialogue"), ("program", "programme"),
    ("gray", "grey"), ("traveling", "travelling"), ("traveled", "travelled"),
    ("canceled", "cancelled"), ("canceling", "cancelling"), ("labeled", "labelled"),
    ("modeling", "modelling"), ("jewelry", "jewellery"), ("skeptical", "sceptical"),
    ("aluminum", "aluminium"), ("tire", "tyre"), ("check", "cheque"), ("plow", "plough"),
    ("enrollment", "enrolment"), ("fulfillment", "fulfilment"), ("artifact", "artefact"),
    ("pajamas", "pyjamas"), ("mom", "mum"), ("sweet", None),
]
US_UK = [(a, b) for a, b in US_UK if b]
# words that are also valid in both varieties with another meaning: skip to avoid noise
AMBIGUOUS = {"check", "program", "practice", "license", "tire", "center"}

# Hand-written variants of the same term (any two of a group in one text is flagged).
VARIANTS = [
    ("email", "e-mail"), ("online", "on-line"), ("livestream", "live stream", "live-stream"),
    ("website", "web site"), ("setup", "set-up"), ("checklist", "check list"),
    ("podcast", "pod cast"), ("login", "log-in"), ("signup", "sign-up"),
    ("okay", "ok", "o.k."), ("ebook", "e-book"), ("inbox", "in-box"),
    ("backend", "back-end"), ("workflow", "work flow"), ("videos", "vidoes"),
]

HINTS = {
    "doubled-word": "Delete the repeated word unless it is deliberate (\"had had\", \"that that\").",
    "us-uk": "Pick one spelling for the whole text, based on your main audience.",
    "variant": "Pick one way to write the term and use it everywhere (a style note helps).",
    "case": "Brand and product names should always use the same capital letters.",
    "oxford-comma": "Pick one list style: with or without the comma before the last \"and\"/\"or\".",
    "apostrophe": "Use one apostrophe style. Mixed ones usually come from pasting text between apps.",
}


def clean_lines(text):
    """Blank out front matter, fenced code, inline code, URLs; keep line numbers."""
    lines = text.splitlines()
    out, in_code, start = [], False, 0
    if lines and lines[0].strip() == "---":
        for i in range(1, len(lines)):
            if lines[i].strip() == "---":
                start = i + 1
                break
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
        line = re.sub(r"https?://\S+|www\.\S+", " ", line)
        line = re.sub(r"\S+@\S+\.\S+", " ", line)
        out.append(line)
    return out


def tokens(line):
    return [(m.group(0), m.start()) for m in re.finditer(r"[A-Za-z][A-Za-z'\u2019]*", line)]


def find_doubled(lines):
    res = []
    prev_last = None  # (word, line_no) from the end of the previous non-empty line
    for n, line in enumerate(lines, 1):
        toks = [t for t, _ in tokens(line)]
        if not toks:
            prev_last = None
            continue
        if prev_last and toks[0].lower() == prev_last[0] and prev_last[0] not in ("had", "that"):
            res.append({"kind": "doubled-word", "line": n, "text": f"{toks[0]} (repeated across a line break)"})
        for a, b in zip(toks, toks[1:]):
            if a.lower() == b.lower() and a.lower() not in ("had", "that"):
                res.append({"kind": "doubled-word", "line": n, "text": f"{a} {b}"})
        prev_last = (toks[-1].lower(), n)
    return res


def word_lines(lines):
    """Map lowercased word -> list of line numbers."""
    d = defaultdict(list)
    for n, line in enumerate(lines, 1):
        for w, _ in tokens(line):
            d[w.lower().replace("\u2019", "'")].append(n)
    return d


def find_us_uk(lines):
    wl = word_lines(lines)
    us_hits, uk_hits = [], []
    for us, uk in US_UK:
        if us in AMBIGUOUS or uk in AMBIGUOUS:
            continue
        if us in wl:
            us_hits.append((us, wl[us][0]))
        if uk in wl:
            uk_hits.append((uk, wl[uk][0]))
    if us_hits and uk_hits:
        us_txt = ", ".join(f"{w} (line {n})" for w, n in us_hits)
        uk_txt = ", ".join(f"{w} (line {n})" for w, n in uk_hits)
        return [{"kind": "us-uk", "line": min(us_hits[0][1], uk_hits[0][1]),
                 "text": f"US: {us_txt} | UK: {uk_txt}"}]
    return []


def phrase_lines(lines, phrase):
    pat = re.compile(r"(?<![\w-])" + re.escape(phrase).replace(r"\ ", r"\s+") + r"(?![\w-])", re.I)
    return [n for n, line in enumerate(lines, 1) if pat.search(line)]


def find_variants(lines, ignore):
    res = []
    for group in VARIANTS:
        found = [(g, phrase_lines(lines, g)) for g in group if g not in ignore]
        found = [(g, ls) for g, ls in found if ls]
        if len(found) > 1:
            res.append({"kind": "variant", "line": min(ls[0] for _, ls in found),
                        "text": " vs ".join(f"\"{g}\" (line {ls[0]}, x{len(ls)})" for g, ls in found)})
    # automatic: "ab" next to "a-b" or "a b" for two-word compounds seen in the text
    flat = [[w.lower() for w, _ in tokens(l)] for l in lines]
    spaced = defaultdict(list)
    for n, ws in enumerate(flat, 1):
        for a, b in zip(ws, ws[1:]):
            if len(a) >= 3 and len(b) >= 3:
                spaced[a + b].append((n, f"{a} {b}"))
    hy = defaultdict(list)
    for n, line in enumerate(lines, 1):
        for m in re.finditer(r"\b([A-Za-z]{3,})-([A-Za-z]{3,})\b", line):
            hy[(m.group(1) + m.group(2)).lower()].append((n, m.group(0).lower()))
    wl = word_lines(lines)
    known = {tuple(sorted(g)) for g in VARIANTS}
    for joined in set(spaced) | set(hy):
        forms = {}
        if joined in wl:
            forms[joined] = wl[joined]
        for n, f in hy.get(joined, []):
            forms.setdefault(f, []).append(n)
        for n, f in spaced.get(joined, []):
            forms.setdefault(f, []).append(n)
        if len(forms) > 1 and not any(f in ignore for f in forms):
            # skip groups already reported by the hand-written list
            if any(set(forms) <= set(g) for g in VARIANTS):
                continue
            res.append({"kind": "variant", "line": min(ls[0] for ls in forms.values()),
                        "text": " vs ".join(f"\"{f}\" (line {ls[0]}, x{len(ls)})" for f, ls in sorted(forms.items()))})
    return res


def find_case(lines, ignore):
    forms = defaultdict(lambda: defaultdict(list))
    for n, line in enumerate(lines, 1):
        if re.match(r"\s*#{1,6}\s", line):  # headings may use Title Case
            continue
        for w, pos in tokens(line):
            if w.lower() in ignore or len(w) < 3 or w.lower() in ("the", "and", "but", "for"):
                continue
            before = line[:pos].rstrip()
            sentence_start = (before == "" or before[-1] in ".!?:\u2026\"\u201c(" or re.fullmatch(r"([-*>+]|\d+[.)])*", before) is not None)
            if sentence_start:
                continue
            forms[w.lower()][w].append(n)
    res = []
    for low, fs in forms.items():
        if len(fs) > 1:
            # a lowercase and a Capitalised form both mid-sentence is the classic inconsistency
            res.append({"kind": "case", "line": min(ls[0] for ls in fs.values()),
                        "text": " vs ".join(f"\"{f}\" (line {ls[0]}, x{len(ls)})" for f, ls in sorted(fs.items()))})
    return res


def find_oxford(lines):
    with_c, without_c = [], []
    item = r"[A-Za-z][A-Za-z-]*"
    pat = re.compile(r"\b(" + item + r"), (" + item + r")(,?) (and|or) (" + item + r")\b")
    for n, line in enumerate(lines, 1):
        for m in pat.finditer(line):
            (with_c if m.group(3) else without_c).append((n, m.group(0)))
    if with_c and without_c:
        return [{"kind": "oxford-comma", "line": min(with_c[0][0], without_c[0][0]),
                 "text": f"with comma: \"{with_c[0][1]}\" (line {with_c[0][0]}); without: \"{without_c[0][1]}\" (line {without_c[0][0]})"}]
    return []


def find_apostrophes(lines):
    straight = curly = None
    for n, line in enumerate(lines, 1):
        if straight is None and re.search(r"[A-Za-z]'[A-Za-z]", line):
            straight = n
        if curly is None and re.search(r"[A-Za-z]\u2019[A-Za-z]", line):
            curly = n
    if straight and curly:
        return [{"kind": "apostrophe", "line": min(straight, curly),
                 "text": f"straight apostrophes (first on line {straight}) and curly ones (first on line {curly})"}]
    return []


def analyse(text, ignore=()):
    ignore = {i.lower() for i in ignore}
    lines = clean_lines(text)
    findings = []
    findings += find_doubled(lines)
    findings += find_us_uk(lines)
    findings += find_variants(lines, ignore)
    findings += find_case(lines, ignore)
    findings += find_oxford(lines)
    findings += find_apostrophes(lines)
    findings.sort(key=lambda f: (f["line"], f["kind"]))
    return findings


def render(name, findings):
    out = []
    for f in findings:
        out.append(f"[{f['kind']}] line {f['line']}: {f['text']}")
    kinds = sorted({f["kind"] for f in findings})
    if kinds:
        out.append("Hints:")
        for k in kinds:
            out.append(f"  {k}: {HINTS[k]}")
        out.append(f"[FIX] {len(findings)} inconsistenc{'y' if len(findings) == 1 else 'ies'} found in {name}")
    else:
        out.append(f"[OK] no inconsistency found in {name}")
    return "\n".join(out)


BAD = """# My Setup Tour

I love my favorite colour of lights. Last week I went to the the studio.
Send me an email and I'll reply. You can also write by e-mail if you prefer.
We organize the shoot, then we edit, and we publish.
We film on Monday, Tuesday and Wednesday. I share tips, tricks, and tools. I'd say it's fine, but it\u2019s not perfect.
I upload to YouTube every Friday. Later I post a clip to Youtube too.
Join the livestream at 6pm, or watch the live stream replay.
"""

GOOD = """# A clean text

I love my favorite color of lights. I upload to YouTube every Friday and I post a clip to YouTube too.
Send me an email and I'll reply. We film on Monday, Tuesday, and Wednesday.
```
the the colour e-mail
```
Visit https://example.com/colour for more.
"""


def selftest():
    kinds = {f["kind"] for f in analyse(BAD)}
    expected = {"doubled-word", "us-uk", "variant", "case", "oxford-comma", "apostrophe"}
    assert expected <= kinds, f"missing kinds: {expected - kinds} (got {kinds})"
    good = analyse(GOOD)
    assert good == [], f"clean sample should have no findings, got {good}"
    # ignore option
    assert not [f for f in analyse(BAD, ignore=["youtube"]) if f["kind"] == "case"]
    # front matter ignored
    assert analyse("---\ntitle: the the\n---\nHello there.\n") == []
    # line numbers
    d = [f for f in analyse(BAD) if f["kind"] == "doubled-word"]
    assert d and d[0]["line"] == 3 and d[0]["text"] == "the the", d
    # doubled across line break
    assert any(f["kind"] == "doubled-word" for f in analyse("We went to the\nthe market.\n"))
    # deliberate "had had" is allowed
    assert analyse("She had had enough.\n") == []
    print("SELFTEST OK")


def main():
    ap = argparse.ArgumentParser(description="Check a draft for small inconsistencies.")
    ap.add_argument("file", nargs="?", help="draft file, or - for standard input")
    ap.add_argument("--json", action="store_true", help="machine-readable output")
    ap.add_argument("--ignore", nargs="*", default=[], help="words or terms to skip (e.g. a brand name)")
    ap.add_argument("--selftest", action="store_true")
    a = ap.parse_args()
    if a.selftest:
        selftest()
        return 0
    if not a.file:
        ap.error("give a file name, - or --selftest")
    if a.file == "-":
        text, name = sys.stdin.read(), "stdin"
    else:
        with open(a.file, encoding="utf-8") as fh:
            text = fh.read()
        name = a.file
    findings = analyse(text, a.ignore)
    if a.json:
        print(json.dumps({"file": name, "findings": findings}, indent=2))
    else:
        print(render(name, findings))
    return 1 if findings else 0


if __name__ == "__main__":
    sys.exit(main())
