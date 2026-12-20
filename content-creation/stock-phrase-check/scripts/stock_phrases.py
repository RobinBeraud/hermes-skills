#!/usr/bin/env python3
"""Find stock phrases (clichés, hype words, empty transitions) in a draft.

Usage:
  stock_phrases.py DRAFT.txt [--extra my_phrases.txt] [--json] [--max-per-100 N]
  stock_phrases.py --selftest
Reads plain text or Markdown. Standard library only, no network.
"""
import argparse, json, re, sys

# category -> list of phrases (matched case-insensitively, whole words)
PHRASES = {
    "opener": [
        "in today's fast-paced world", "in today's digital age", "in the ever-evolving world of",
        "in the ever-changing landscape of", "in this day and age", "have you ever wondered",
        "since the dawn of time", "when it comes to",
    ],
    "hype": [
        "game-changer", "game changer", "game-changing", "revolutionary", "cutting-edge",
        "next level", "take it to the next level", "unlock the power of", "unleash the power of",
        "supercharge", "skyrocket", "mind-blowing", "secret sauce", "best-kept secret",
        "world-class", "seamless", "seamlessly", "elevate your", "ultimate guide",
    ],
    "empty-transition": [
        "it's important to note that", "it is important to note that", "it's worth noting that",
        "it is worth noting that", "needless to say", "at the end of the day",
        "without further ado", "let's dive in", "let's dive into", "dive deep into",
        "delve into", "delve deeper", "navigate the complexities", "a testament to",
        "in conclusion", "in a nutshell", "last but not least", "first and foremost",
    ],
    "vague-filler": [
        "a wide range of", "a variety of", "plays a crucial role", "plays a vital role",
        "rich tapestry", "myriad of", "a plethora of", "in order to", "due to the fact that",
        "the fact of the matter is", "at this point in time",
    ],
    "engagement-bait": [
        "smash that like button", "don't forget to like and subscribe", "hit the bell",
        "you won't believe", "this will change your life", "nobody is talking about",
    ],
}

HINTS = {
    "opener": "Start with the first concrete thing: a fact, a scene, or the reader's problem.",
    "hype": "Replace with the specific result or detail that made you want to say it.",
    "empty-transition": "Delete it; the sentence usually works without it.",
    "vague-filler": "Say what, how many or how; or shorten (\"in order to\" -> \"to\").",
    "engagement-bait": "Ask for the action in your own words, and say what the reader gets.",
    "custom": "Your own list: decide if it still fits your voice.",
}


def load_extra(path):
    out = []
    with open(path, encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if line and not line.startswith("#"):
                out.append(line)
    return out


def strip_noise(text):
    """Blank out front matter and code blocks, keeping line numbers."""
    lines = text.split("\n")
    out, in_code = [], False
    if lines and lines[0].strip() == "---":
        for i in range(1, len(lines)):
            if lines[i].strip() == "---":
                lines[: i + 1] = [""] * (i + 1)
                break
    for l in lines:
        if l.strip().startswith("```"):
            in_code = not in_code
            out.append("")
        else:
            out.append("" if in_code else l)
    return out


def normalise(s):
    return s.replace("\u2019", "'").replace("\u2018", "'")


def compile_all(extra):
    items = []
    for cat, phrases in PHRASES.items():
        for p in phrases:
            items.append((cat, p))
    for p in extra:
        items.append(("custom", p))
    comp = []
    for cat, p in items:
        rx = re.compile(r"(?<![\w'-])" + re.escape(p.lower()).replace(r"\ ", r"\s+") + r"(?![\w-])")
        comp.append((cat, p, rx))
    return comp


def analyse(text, extra=()):
    lines = strip_noise(text)
    comp = compile_all(extra)
    hits = []
    words = 0
    for n, line in enumerate(lines, 1):
        words += len(re.findall(r"[\w'-]+", line))
        low = normalise(line).lower()
        taken = []  # avoid double counting overlapping phrases on a line
        cands = []
        for cat, p, rx in comp:
            for m in rx.finditer(low):
                cands.append((m.start(), m.end(), cat, p))
        # prefer longest match when spans overlap
        cands.sort(key=lambda c: (-(c[1] - c[0]), c[0]))
        for s, e, cat, p in cands:
            if any(s < te and e > ts for ts, te in taken):
                continue
            taken.append((s, e))
            hits.append({"line": n, "col": s, "category": cat, "phrase": p, "text": line.strip()[:120]})
    hits.sort(key=lambda h: (h["line"], h["col"]))
    return hits, words


def report(path, hits, words, max_per_100):
    counts = {}
    for h in hits:
        counts[h["phrase"]] = counts.get(h["phrase"], 0) + 1
    density = (len(hits) * 100.0 / words) if words else 0.0
    out = [f"{path}: {words} words, {len(hits)} stock phrase(s), {density:.1f} per 100 words"]
    for h in hits:
        out.append(f"[{h['category']}] line {h['line']}: \"{h['phrase']}\"")
    reps = [(p, c) for p, c in counts.items() if c > 1]
    for p, c in sorted(reps, key=lambda x: -x[1]):
        out.append(f"[REPEAT] \"{p}\" appears {c} times")
    if hits:
        out.append("Hints:")
        for cat in sorted({h["category"] for h in hits}):
            out.append(f"  {cat}: {HINTS[cat]}")
    too_dense = density > max_per_100
    if too_dense:
        out.append(f"[FIX] density {density:.1f} per 100 words is above the limit of {max_per_100}")
    return "\n".join(out), too_dense


def selftest():
    bad = ("In today's fast-paced world, content is a game-changer.\n"
           "It's important to note that you should delve into the data.\n"
           "Let\u2019s dive in. We will delve into it again.\n"
           "```\ngame-changer in code\n```\n")
    hits, words = analyse(bad)
    phrases = [h["phrase"] for h in hits]
    for want in ["in today's fast-paced world", "game-changer", "it's important to note that",
                 "delve into", "let's dive in"]:
        assert want in phrases, (want, phrases)
    assert phrases.count("delve into") == 2, phrases
    assert all(h["line"] != 5 for h in hits), "code block should be ignored"
    clean = "I tested three tripods on a windy beach. Only one stayed upright.\n"
    h2, _ = analyse(clean)
    assert h2 == [], h2
    h3, _ = analyse("We say 'indelve' and seamlessly! Also a seamless trip.")
    assert [h["phrase"] for h in h3] == ["seamlessly", "seamless"], h3
    h4, _ = analyse("Our mantra: lean in.", extra=["lean in"])
    assert h4 and h4[0]["category"] == "custom", h4
    h5, _ = analyse("It is a game-changing, game changer idea.")
    assert len(h5) == 2, h5
    print("SELFTEST OK")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("file", nargs="?", help="draft file, or - for stdin")
    ap.add_argument("--extra", help="file with your own phrases, one per line")
    ap.add_argument("--json", action="store_true")
    ap.add_argument("--max-per-100", type=float, default=1.5, help="density limit (default 1.5 phrases per 100 words)")
    ap.add_argument("--selftest", action="store_true")
    a = ap.parse_args()
    if a.selftest:
        return selftest()
    if not a.file:
        ap.error("give a draft file or --selftest")
    text = sys.stdin.read() if a.file == "-" else open(a.file, encoding="utf-8").read()
    extra = load_extra(a.extra) if a.extra else []
    hits, words = analyse(text, extra)
    if a.json:
        print(json.dumps({"words": words, "hits": hits}, ensure_ascii=False, indent=2))
        return
    txt, bad = report(a.file, hits, words, a.max_per_100)
    print(txt)
    sys.exit(1 if bad else 0)


if __name__ == "__main__":
    main()
