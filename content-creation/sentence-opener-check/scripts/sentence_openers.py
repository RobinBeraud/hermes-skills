#!/usr/bin/env python3
"""Sentence opener check for drafts (Markdown or plain text).

Reports runs of consecutive sentences that start with the same word,
runs of paragraphs that start with the same word, and a single opener
that dominates the whole text. Python 3 standard library only.
"""
import argparse
import json
import re
import sys
from collections import Counter

ABBREV = {"mr", "mrs", "ms", "dr", "prof", "st", "vs", "etc", "e.g", "i.e", "approx", "no"}


def prose_paragraphs(raw):
    """Return list of (start_line, text) for prose paragraphs only."""
    paras, cur, start = [], [], None
    in_code = False
    in_front = False

    def flush():
        nonlocal cur, start
        if cur:
            paras.append((start, " ".join(cur)))
        cur, start = [], None

    for i, line in enumerate(raw.splitlines(), 1):
        s = line.strip()
        if i == 1 and s == "---":
            in_front = True
            continue
        if in_front:
            if s == "---":
                in_front = False
            continue
        if s.startswith("```"):
            in_code = not in_code
            flush()
            continue
        structural = re.match(r"^(#{1,6}\s|[-*+]\s|\d+[.)]\s|>|\||!\[|<)", s) or s in ("---", "***", "___")
        if in_code or not s or structural:
            flush()
            continue
        if start is None:
            start = i
        cur.append(s)
    flush()
    return paras


def split_sentences(text):
    text = re.sub(r"\s+", " ", text).strip()
    parts, buf = [], ""
    for tok in re.split(r"(?<=[.!?])\s+(?=[\"'(\[]?[A-Z0-9])", text):
        buf = (buf + " " + tok).strip() if buf else tok
        last = re.findall(r"([A-Za-z.]+)[.!?]$", buf)
        if last and last[0].lower().rstrip(".") in ABBREV:
            continue
        parts.append(buf)
        buf = ""
    if buf:
        parts.append(buf)
    return parts


def opener(sentence):
    s = re.sub(r"^[\s\"'“”‘’(\[*_#>]+", "", sentence)
    m = re.match(r"[A-Za-z0-9][A-Za-z0-9'’-]*", s)
    if not m:
        return None
    w = m.group(0).lower().replace("’", "'")
    return w


def analyze(raw, run=3, para_run=3, share=0.25, min_sentences=8):
    paras = prose_paragraphs(raw)
    all_open, flags = [], []
    para_open = []
    for start, text in paras:
        sents = split_sentences(text)
        ops = [opener(s) for s in sents]
        ops = [o for o in ops if o]
        if not ops:
            continue
        all_open.extend(ops)
        para_open.append((start, ops[0]))
        i = 0
        while i < len(ops):
            j = i
            while j + 1 < len(ops) and ops[j + 1] == ops[i]:
                j += 1
            n = j - i + 1
            if n >= run:
                flags.append({"type": "RUN", "line": start, "word": ops[i], "count": n})
            i = j + 1
    i = 0
    while i < len(para_open):
        j = i
        while j + 1 < len(para_open) and para_open[j + 1][1] == para_open[i][1]:
            j += 1
        n = j - i + 1
        if n >= para_run:
            flags.append({"type": "PARA", "line": para_open[i][0], "word": para_open[i][1], "count": n})
        i = j + 1
    counts = Counter(all_open)
    total = len(all_open)
    if total >= min_sentences:
        for w, c in counts.most_common(3):
            if c / total > share:
                flags.append({"type": "SHARE", "word": w, "count": c, "total": total,
                              "percent": round(100 * c / total)})
    return {"sentences": total, "paragraphs": len(paras),
            "top": counts.most_common(5), "flags": flags}


def render(path, r):
    out = [f"{path}: {r['sentences']} sentences, {r['paragraphs']} paragraphs"]
    if r["top"]:
        out.append("Top openers: " + ", ".join(f'"{w}" x{c}' for w, c in r["top"]))
    for f in r["flags"]:
        if f["type"] == "RUN":
            out.append(f'[RUN] line {f["line"]}: {f["count"]} sentences in a row start with "{f["word"]}"')
        elif f["type"] == "PARA":
            out.append(f'[PARA] line {f["line"]}: {f["count"]} paragraphs in a row start with "{f["word"]}"')
        else:
            out.append(f'[SHARE] "{f["word"]}" opens {f["count"]} of {f["total"]} sentences ({f["percent"]}%)')
    out.append(f"[FIX] {len(r['flags'])} spot(s) to look at." if r["flags"] else "[OK] nothing flagged.")
    return "\n".join(out)


BAD = ("I started filming last spring. I bought a cheap light. I tried three angles. "
       "I posted every day. It was hard.\n\n"
       "Then the views came. Then the comments came. Then the emails came.\n\n"
       "We learned a lot. We changed the plan. We kept going. The year ended well. "
       "I rested. Nothing else mattered.\n\n"
       "Today I share the plan.\n\nToday I share the budget.\n\nToday I share the tools.\n")
GOOD = ("Last spring I started filming with a cheap light. Three angles later, the setup finally felt right. "
        "Posting daily was hard.\n\nViews arrived first. Comments followed, and soon emails too.\n\n"
        "The plan changed often. Why keep going? Because each small fix paid off. Dr. Lee agreed.\n")


def selftest():
    r = analyze(BAD)
    types = {f["type"] for f in r["flags"]}
    assert {"RUN", "PARA", "SHARE"} <= types, r
    run_words = {f["word"] for f in r["flags"] if f["type"] == "RUN"}
    assert "i" in run_words and "then" in run_words, r
    g = analyze(GOOD)
    assert not g["flags"], g
    assert split_sentences("Dr. Lee agreed. Then we left.") == ["Dr. Lee agreed.", "Then we left."]
    assert opener('"Hello there." she said') == "hello"
    assert analyze("")["sentences"] == 0
    print("selftest passed")


def main():
    ap = argparse.ArgumentParser(description="Flag repeated sentence and paragraph openers in a draft.")
    ap.add_argument("file", nargs="?", help="text or Markdown file, or - for standard input")
    ap.add_argument("--run", type=int, default=3, help="same opener this many sentences in a row (default 3)")
    ap.add_argument("--para-run", type=int, default=3, help="same opener this many paragraphs in a row (default 3)")
    ap.add_argument("--share", type=float, default=0.25, help="one opener above this share of all sentences (default 0.25)")
    ap.add_argument("--min-sentences", type=int, default=8, help="skip the share check below this many sentences")
    ap.add_argument("--json", action="store_true")
    ap.add_argument("--selftest", action="store_true")
    a = ap.parse_args()
    if a.selftest:
        selftest()
        return 0
    if not a.file:
        ap.error("give a file, or - for standard input")
    raw = sys.stdin.read() if a.file == "-" else open(a.file, encoding="utf-8").read()
    r = analyze(raw, a.run, a.para_run, a.share, a.min_sentences)
    print(json.dumps(r, indent=2) if a.json else render(a.file, r))
    return 1 if r["flags"] else 0


if __name__ == "__main__":
    sys.exit(main())
