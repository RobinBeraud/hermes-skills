#!/usr/bin/env python3
"""Find hedging words (maybe, kind of, I think...) in a draft and flag stacked hedges.

Usage:
  hedging_check.py DRAFT.txt [--extra my_hedges.txt] [--json] [--max-per-100 N]
  hedging_check.py -            (read standard input)
  hedging_check.py --selftest
Plain text or Markdown. Standard library only, no network.
"""
import argparse, json, re, sys

HEDGES = {
    "self-doubt": [
        "i think", "i guess", "i suppose", "i feel like", "i believe", "i hope",
        "in my opinion", "imho", "i'm no expert", "i am no expert", "i'm not an expert",
        "i am not an expert", "i could be wrong", "take this with a grain of salt",
        "i'm not sure", "i am not sure", "not sure if",
    ],
    "softener": [
        "maybe", "perhaps", "possibly", "probably", "sort of", "kind of", "somewhat",
        "a bit", "a little bit", "a little", "more or less", "in a way", "tends to",
        "seems to", "seem to", "appears to", "might", "could be",
    ],
    "weak-intensifier": [
        "just", "really", "very", "quite", "pretty much", "basically", "actually",
        "literally", "simply", "rather", "fairly",
    ],
    "apology": [
        "sorry if", "sorry for the long", "this might be a silly", "this may sound silly",
        "bear with me", "excuse my",
    ],
}

HINTS = {
    "self-doubt": "If you do know, state it. If you are unsure, say what you checked and what you did not.",
    "softener": "Keep it only where the fact is truly uncertain; otherwise write the plain sentence.",
    "weak-intensifier": "Usually delete; the sentence rarely loses meaning. Replace with a real detail if you need emphasis.",
    "apology": "Cut the apology; start with the point. The reader came for it.",
    "custom": "Your own list: decide if it still fits your voice.",
}


def strip_markup(text):
    """Drop front matter and fenced code blocks, keeping line numbers by blanking lines."""
    lines = text.splitlines()
    out, in_code = [], False
    start = 0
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
        out.append("" if in_code else line)
    return out


def norm(s):
    return s.replace("\u2019", "'").replace("\u2018", "'").lower()


def build_patterns(extra):
    pats = []
    for cat, words in HEDGES.items():
        for w in words:
            pats.append((cat, w))
    for w in extra:
        pats.append(("custom", w.lower()))
    # longest first so "a little bit" wins over "a little"
    pats.sort(key=lambda p: -len(p[1]))
    return [(cat, w, re.compile(r"(?<![\w'])" + re.escape(w) + r"(?![\w'])")) for cat, w in pats]


def split_sentences(line):
    return [s for s in re.split(r"(?<=[.!?])\s+", line) if s.strip()]


def analyse(text, extra=()):
    lines = strip_markup(text)
    pats = build_patterns(extra)
    hits, stacked, words = [], [], 0
    for n, raw in enumerate(lines, 1):
        words += len(re.findall(r"[A-Za-z0-9'\u2019-]+", raw))
        for sent in split_sentences(raw):
            low = norm(sent)
            taken = []  # (start, end) spans already matched by a longer phrase
            sent_hits = []
            for cat, w, rx in pats:
                for m in rx.finditer(low):
                    if any(m.start() < e and m.end() > s for s, e in taken):
                        continue
                    taken.append((m.start(), m.end()))
                    sent_hits.append({"category": cat, "phrase": w, "line": n})
            hits.extend(sent_hits)
            if len(sent_hits) >= 2:
                stacked.append({"line": n, "sentence": sent.strip(),
                                "phrases": [h["phrase"] for h in sent_hits]})
    hits.sort(key=lambda h: h["line"])
    return {"words": words, "hits": hits, "stacked": stacked}


def render(res, name, limit):
    w, hits = res["words"], res["hits"]
    dens = (100.0 * len(hits) / w) if w else 0.0
    out = [f"{name}: {w} words, {len(hits)} hedge(s), {dens:.1f} per 100 words"]
    for h in hits:
        out.append(f"[{h['category']}] line {h['line']}: \"{h['phrase']}\"")
    for s in res["stacked"]:
        out.append(f"[STACKED] line {s['line']}: {', '.join(s['phrases'])} -> \"{s['sentence']}\"")
    cats = sorted({h["category"] for h in hits})
    if cats:
        out.append("Hints:")
        for c in cats:
            out.append(f"  {c}: {HINTS[c]}")
    bad = dens > limit
    if bad:
        out.append(f"[FIX] density {dens:.1f} per 100 words is above the limit of {limit}")
    return "\n".join(out), bad


def load_extra(path):
    with open(path, encoding="utf-8") as f:
        return [l.strip() for l in f if l.strip() and not l.strip().startswith("#")]


def selftest():
    bad = ("I think this is maybe a good idea. I\u2019m no expert, but it kind of works.\n"
           "Just really simple, honestly.\n\n```\nmaybe perhaps just\n```\n"
           "Sorry if this is long. It might be a little bit slow.\n")
    r = analyse(bad)
    phrases = [h["phrase"] for h in r["hits"]]
    assert "i think" in phrases and "maybe" in phrases, phrases
    assert "i'm no expert" in phrases, phrases          # curly apostrophe
    assert "kind of" in phrases and "just" in phrases and "really" in phrases, phrases
    assert "a little bit" in phrases and "a little" not in phrases, phrases  # longest wins
    assert "sorry if" in phrases, phrases
    assert all(h["line"] != 5 for h in r["hits"]), "code block must be ignored"
    assert r["stacked"] and r["stacked"][0]["line"] == 1, r["stacked"]
    clean = "The recipe takes twenty minutes. Heat the pan, add the oil, stir."
    c = analyse(clean)
    assert c["hits"] == [], c
    assert analyse("Justice and adjust are fine; so is a bitter taste.")["hits"] == []  # whole words
    assert [h["phrase"] for h in analyse("We never ship on Fridays.", ["on fridays"])["hits"]] == ["on fridays"]
    assert analyse("---\ntitle: maybe\n---\nPlain text.")["hits"] == []  # front matter
    print("SELFTEST OK")


def main():
    ap = argparse.ArgumentParser(description="Find hedging language in a draft.")
    ap.add_argument("file", nargs="?", help="draft file, or - for stdin")
    ap.add_argument("--extra", help="file with your own phrases, one per line")
    ap.add_argument("--json", action="store_true")
    ap.add_argument("--max-per-100", type=float, default=3.0)
    ap.add_argument("--selftest", action="store_true")
    a = ap.parse_args()
    if a.selftest:
        selftest()
        return 0
    if not a.file:
        ap.error("give a draft file, - for stdin, or --selftest")
    text = sys.stdin.read() if a.file == "-" else open(a.file, encoding="utf-8").read()
    res = analyse(text, load_extra(a.extra) if a.extra else [])
    if a.json:
        print(json.dumps(res, indent=2, ensure_ascii=False))
        w = res["words"]
        return 1 if w and 100.0 * len(res["hits"]) / w > a.max_per_100 else 0
    msg, bad = render(res, "stdin" if a.file == "-" else a.file, a.max_per_100)
    print(msg)
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
