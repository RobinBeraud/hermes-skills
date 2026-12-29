#!/usr/bin/env python3
"""Find vague amounts, sizes and time words in a draft ("a lot of", "many", "huge", "recently").

Usage:
  vague_check.py DRAFT.md [--max-per-100 N] [--allow FILE] [--json]
  vague_check.py -            (read standard input)
  vague_check.py --selftest
Plain text or Markdown. Standard library only, no network.
Each hit is a spot where a concrete number, name or date could replace a fuzzy word.
"""
import argparse, json, re, sys

# category -> list of phrases (lowercase). Longer phrases are matched first.
CATEGORIES = {
    "amount": [
        "a lot of", "lots of", "a ton of", "tons of", "loads of", "plenty of", "a bunch of",
        "a number of", "a couple of", "a few", "several", "many", "numerous", "countless",
        "multiple", "various", "some people", "most people", "a majority of", "a handful of",
        "a large number of", "a huge amount of", "an enormous amount of", "so many", "too many",
    ],
    "size": [
        "huge", "massive", "enormous", "giant", "tiny", "big", "small", "large", "major",
        "significant", "substantial", "considerable", "dramatic", "dramatically", "significantly",
        "greatly", "drastically", "hugely", "vastly",
    ],
    "time": [
        "a long time", "a while", "a while ago", "for ages", "forever", "recently", "lately",
        "soon", "shortly", "in the near future", "some day", "someday", "at some point",
        "a few days", "a few weeks", "a few months", "a few years", "for years", "ages ago",
        "the other day", "back in the day", "quite soon", "very soon", "in a bit",
    ],
    "result": [
        "better results", "great results", "amazing results", "good results", "much better",
        "way better", "a lot better", "a lot more", "a lot less", "much more", "much less",
        "more engagement", "more views", "more sales", "more followers", "a lot faster",
        "way faster", "so much faster",
    ],
}

DEFAULT_LIMIT = 3.0  # hits per 100 words

FIX_HINT = {
    "amount": "how many? give a number, a range you counted, or a name",
    "size": "how big? give a measurement, a before/after, or a comparison",
    "time": "when? give a date, a month or a duration",
    "result": "how much better? give the real figure, or say you did not measure it",
}


def strip_markup(text):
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
        line = re.sub(r"(?<!\w)[#@]\w+", " ", line)
        line = re.sub(r"^\s*#{1,6}\s", "", line)
        line = re.sub(r"^\s*>\s?", "", line)  # block quote marker (the quote itself is skipped below)
        out.append(line)
    return out


def build_patterns(allow):
    pats = []
    for cat, phrases in CATEGORIES.items():
        for p in phrases:
            if p in allow:
                continue
            pats.append((cat, p, re.compile(r"(?<![\w'])" + re.escape(p).replace(r"\ ", r"\s+") + r"(?![\w'])", re.I)))
    pats.sort(key=lambda x: -len(x[1]))
    return pats


def analyse(text, allow=()):
    allow = {a.strip().lower() for a in allow if a.strip()}
    pats = build_patterns(allow)
    raw_lines = text.splitlines()
    lines = strip_markup(text)
    res = {"words": 0, "hits": [], "by_category": {c: 0 for c in CATEGORIES}}
    quoted = set()
    for n, raw in enumerate(raw_lines, 1):
        if raw.lstrip().startswith(">"):
            quoted.add(n)
    for n, line in enumerate(lines, 1):
        res["words"] += len(re.findall(r"[A-Za-z0-9'\u2019-]+", line))
        if n in quoted:
            continue
        taken = []  # spans already matched by a longer phrase
        for cat, p, rx in pats:
            for m in rx.finditer(line):
                s, e = m.span()
                if any(s < te and e > ts for ts, te in taken):
                    continue
                # a number right before or after means it is already concrete ("a few 3-minute clips" is still flagged, "3 big wins" is not)
                before = line[max(0, s - 12):s]
                if p in ("a few", "several", "many", "multiple", "various") and re.search(r"\d\s*$", before):
                    continue
                taken.append((s, e))
                ctx = line.strip()
                res["hits"].append({"line": n, "category": cat, "phrase": m.group(0).lower(), "context": ctx[:160]})
                res["by_category"][cat] += 1
    res["hits"].sort(key=lambda h: (h["line"], h["phrase"]))
    return res


def per100(count, words):
    return round(100.0 * count / words, 1) if words else 0.0


def render(path, res, limit):
    w, total = res["words"], len(res["hits"])
    out = ["%s: %d words | %d vague term(s) (%.1f/100) | amount %d, size %d, time %d, result %d" % (
        path, w, total, per100(total, w), res["by_category"]["amount"], res["by_category"]["size"],
        res["by_category"]["time"], res["by_category"]["result"])]
    for h in res["hits"]:
        out.append('[%s] line %d: "%s" in: %s' % (h["category"], h["line"], h["phrase"], h["context"]))
    exceeded = per100(total, w) > limit
    if exceeded:
        out.append("[FIX] %.1f vague terms per 100 words, limit %.1f" % (per100(total, w), limit))
        for cat, cnt in res["by_category"].items():
            if cnt:
                out.append("[ASK] %s (%d): %s" % (cat, cnt, FIX_HINT[cat]))
    return "\n".join(out), exceeded


def selftest():
    bad = (
        "# My week\n\n"
        "I have been doing this for a long time and recently I got a lot of messages.\n"
        "Many people say the results are huge, and my channel grew significantly.\n"
        "I posted 3 videos and 5 reels, and several of them did well.\n"
        "> Quote: lots of folks say this is a big deal.\n"
        "Code: `a lot of` stays quiet, see https://example.com/a-lot-of and #tonsoffun.\n"
        "```\nmany huge things\n```\n"
    )
    r = analyse(bad)
    phrases = [h["phrase"] for h in r["hits"]]
    assert "a long time" in phrases, phrases
    assert "recently" in phrases, phrases
    assert "a lot of" in phrases and phrases.count("a lot of") == 1, phrases  # code/url/quote ignored
    assert "many" in phrases and "huge" in phrases and "significantly" in phrases, phrases
    assert any(h["phrase"] == "several" and h["line"] == 5 for h in r["hits"]), r["hits"]
    assert "lots of" not in phrases, phrases          # block quote skipped
    assert not any(h["line"] in (7, 8) for h in r["hits"]), r["hits"]  # code fence lines
    # longest phrase wins: "a long time" is not also reported as "a long"/"long"
    assert all(h["phrase"] != "a while" for h in r["hits"])
    # numbers make a quantity concrete
    r2 = analyse("I made 3 several plans.")
    assert r2["hits"] == [], r2["hits"]
    r2b = analyse("Several plans failed.")
    assert [h["phrase"] for h in r2b["hits"]] == ["several"], r2b["hits"]
    good = "I posted 12 videos between 3 March and 28 April. Views went from 410 to 1,950 per video."
    g = analyse(good)
    assert g["hits"] == [], g["hits"]
    # allow list
    r3 = analyse("It was big news.", allow=["big"])
    assert r3["hits"] == [], r3["hits"]
    # multi-space and capital letters
    r4 = analyse("A  LOT  OF people came.")
    assert len(r4["hits"]) == 1 and r4["hits"][0]["category"] == "amount", r4["hits"]
    # limit logic
    txt, exceeded = render("x", r, DEFAULT_LIMIT)
    assert exceeded and "[FIX]" in txt and "[ASK] amount" in txt, txt
    txt2, exceeded2 = render("x", g, DEFAULT_LIMIT)
    assert not exceeded2 and "[FIX]" not in txt2, txt2
    print("SELFTEST OK")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("file", nargs="?", help="draft file, or - for standard input")
    ap.add_argument("--max-per-100", type=float, default=DEFAULT_LIMIT, help="vague terms allowed per 100 words (default 3.0)")
    ap.add_argument("--allow", help="file with phrases that are fine, one per line, # for comments")
    ap.add_argument("--json", action="store_true", help="machine-readable output")
    ap.add_argument("--selftest", action="store_true")
    a = ap.parse_args()
    if a.selftest:
        selftest()
        return 0
    if not a.file:
        ap.error("give a draft file, - for stdin, or --selftest")
    text = sys.stdin.read() if a.file == "-" else open(a.file, encoding="utf-8", errors="replace").read()
    allow = []
    if a.allow:
        with open(a.allow, encoding="utf-8") as f:
            allow = [l.split("#")[0].strip() for l in f if l.split("#")[0].strip()]
    res = analyse(text, allow)
    name = "stdin" if a.file == "-" else a.file
    txt, exceeded = render(name, res, a.max_per_100)
    if a.json:
        res["limit_per_100"] = a.max_per_100
        res["exceeded"] = exceeded
        print(json.dumps(res, indent=2))
    else:
        print(txt)
    return 1 if exceeded else 0


if __name__ == "__main__":
    sys.exit(main())
