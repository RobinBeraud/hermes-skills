#!/usr/bin/env python3
"""Find short, self-contained, quotable lines in a transcript or article (txt, md, srt, vtt).

Usage:
  python3 quote_finder.py FILE [--top 10] [--min-words 6] [--max-words 22]
  python3 quote_finder.py --selftest

Heuristics only (no AI, no network). The agent still has to read and choose.
"""
import re
import sys
import argparse

# Words at the start of a sentence that usually point back to something said earlier.
DANGLING = {"this", "that", "these", "those", "it", "they", "he", "she", "them", "so", "and",
            "but", "or", "because", "also", "then", "which", "such", "however", "anyway"}
FILLERS = {"um", "uh", "like", "basically", "actually", "literally", "you know", "i mean", "kind of", "sort of"}
CONTRAST = re.compile(r"\b(not|never|instead of|rather than|but|without|stop|start|more than|less than)\b", re.I)
ADVICE = re.compile(r"\b(you|your|if you|don't|do not|always|never|only|every|nobody|everyone)\b", re.I)
SRT_TIME = re.compile(r"^\d{1,2}:\d{2}:\d{2}[,.]\d{3}\s*-->")
VTT_TIME = re.compile(r"^(\d{1,2}:)?\d{2}:\d{2}[,.]\d{3}\s*-->")


def clean_text(raw):
    """Remove subtitle numbering, timestamps, WEBVTT header and simple tags."""
    out = []
    for line in raw.splitlines():
        s = line.strip()
        if not s or s.upper().startswith("WEBVTT") or s.isdigit():
            continue
        if SRT_TIME.match(s) or VTT_TIME.match(s):
            continue
        s = re.sub(r"<[^>]+>", "", s)
        s = re.sub(r"^#+\s*", "", s)
        out.append(s)
    return " ".join(out)


def split_sentences(text):
    text = re.sub(r"\s+", " ", text)
    parts = re.split(r"(?<=[.!?])\s+(?=[A-Z\"'])", text)
    return [p.strip() for p in parts if p.strip()]


def score(sentence, min_words, max_words):
    words = re.findall(r"[A-Za-z']+", sentence)
    n = len(words)
    reasons = []
    if n < min_words or n > max_words:
        return None, ["length"]
    first = words[0].lower() if words else ""
    if first in DANGLING:
        return None, ["starts with '%s' (needs earlier context)" % first]
    if sentence.endswith("?"):
        reasons.append("question")
    s = 0
    s += 2 if 8 <= n <= 16 else 1
    if CONTRAST.search(sentence):
        s += 2
        reasons.append("contrast")
    if ADVICE.search(sentence):
        s += 1
        reasons.append("direct advice")
    low = sentence.lower()
    if any(re.search(r"\b" + re.escape(f) + r"\b", low) for f in FILLERS):
        s -= 2
        reasons.append("filler words")
    if re.search(r"\d", sentence):
        reasons.append("contains a number: verify it")
    if "," not in sentence:
        s += 1
        reasons.append("one clean clause")
    return s, reasons


def find(text, top, min_words, max_words):
    seen, results = set(), []
    for i, sent in enumerate(split_sentences(text)):
        key = re.sub(r"\W+", " ", sent.lower()).strip()
        if key in seen:
            continue
        seen.add(key)
        sc, reasons = score(sent, min_words, max_words)
        if sc is None:
            continue
        results.append((sc, i, sent, reasons))
    results.sort(key=lambda r: (-r[0], r[1]))
    return results[:top]


def selftest():
    sample = """1
00:00:01,000 --> 00:00:04,000
Most people edit for hours. Um, it was basically fine.

2
00:00:04,500 --> 00:00:08,000
Stop polishing your intro and start showing the result in five seconds.
This is why it matters.
Your first ten seconds are a promise, not a warm-up.
Your first ten seconds are a promise, not a warm-up.
Short one.
"""
    res = find(clean_text(sample), 5, 6, 22)
    texts = [r[2] for r in res]
    assert "Stop polishing your intro and start showing the result in five seconds." in texts, texts
    assert not any(t.startswith("This is") for t in texts), texts
    assert not any("Um," in t for t in texts), texts
    assert sum(t.startswith("Your first ten") for t in texts) == 1, texts
    assert "00:00" not in clean_text(sample)
    print("selftest OK (%d candidates)" % len(res))


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("file", nargs="?")
    ap.add_argument("--top", type=int, default=10)
    ap.add_argument("--min-words", type=int, default=6)
    ap.add_argument("--max-words", type=int, default=22)
    ap.add_argument("--selftest", action="store_true")
    a = ap.parse_args()
    if a.selftest:
        return selftest()
    if not a.file:
        ap.error("give a FILE or use --selftest")
    with open(a.file, encoding="utf-8", errors="replace") as f:
        text = clean_text(f.read())
    res = find(text, a.top, a.min_words, a.max_words)
    if not res:
        print("No candidate found. Try --min-words 4 or --max-words 30.")
        return 1
    for rank, (sc, idx, sent, reasons) in enumerate(res, 1):
        print("%d. [score %d] %s" % (rank, sc, sent))
        print("   why: %s | sentence #%d in the text" % (", ".join(reasons) or "length fits", idx + 1))
    return 0


if __name__ == "__main__":
    sys.exit(main())
