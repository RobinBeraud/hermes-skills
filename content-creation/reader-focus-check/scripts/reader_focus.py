#!/usr/bin/env python3
"""Measure how much a draft talks about the writer (I, my, we) versus the reader (you, your).

Usage:
  python3 reader_focus.py draft.md
  python3 reader_focus.py draft.txt --json
  python3 reader_focus.py --selftest
Standard library only. English text.
"""
import argparse, json, re, sys

SELF = {"i", "me", "my", "mine", "myself", "we", "us", "our", "ours", "ourselves", "i'm", "i've", "i'll", "i'd", "we're", "we've", "we'll", "we'd"}
READER = {"you", "your", "yours", "yourself", "you're", "you've", "you'll", "you'd"}
WORD = re.compile(r"[A-Za-z]+(?:'[A-Za-z]+)?")


def clean(text):
    text = re.sub(r"```.*?```", " ", text, flags=re.S)       # code blocks
    text = re.sub(r"`[^`]*`", " ", text)                        # inline code
    text = re.sub(r"!?\[([^\]]*)\]\([^)]*\)", r"\1", text)      # links -> label
    text = re.sub(r"https?://\S+", " ", text)                   # bare URLs
    text = re.sub(r"^\s{0,3}#{1,6}\s*", "", text, flags=re.M)   # heading marks
    text = re.sub(r"^\s*>\s?", "", text, flags=re.M)            # quote marks
    text = text.replace("\u2019", "'")
    return text


def words(s):
    return [w.lower() for w in WORD.findall(s)]


def sentences(par):
    parts = re.split(r"(?<=[.!?])\s+|\n+", par)
    return [p.strip() for p in parts if p.strip()]


def analyse(text):
    paras = [p.strip() for p in re.split(r"\n\s*\n", clean(text)) if p.strip()]
    total_self = total_reader = total_words = 0
    first_self = first_reader = total_sent = 0
    per_par = []
    for i, p in enumerate(paras, 1):
        w = words(p)
        s = sum(1 for x in w if x in SELF)
        r = sum(1 for x in w if x in READER)
        total_self += s; total_reader += r; total_words += len(w)
        for sent in sentences(p):
            sw = words(sent)
            if not sw:
                continue
            total_sent += 1
            if sw[0] in {"i", "i'm", "i've", "i'll", "i'd", "we", "we're", "we've", "we'll", "we'd", "my", "our"}:
                first_self += 1
            if sw[0] in READER:
                first_reader += 1
        per_par.append({"paragraph": i, "words": len(w), "self": s, "reader": r,
                        "preview": p[:70].replace("\n", " ")})
    # flag paragraphs of 25+ words with self words and no reader word
    flagged = [x for x in per_par if x["words"] >= 25 and x["self"] > 0 and x["reader"] == 0]
    return {
        "words": total_words, "paragraphs": len(paras), "sentences": total_sent,
        "self_words": total_self, "reader_words": total_reader,
        "sentences_starting_with_self": first_self,
        "sentences_starting_with_you": first_reader,
        "self_per_100_words": round(100 * total_self / total_words, 1) if total_words else 0.0,
        "reader_per_100_words": round(100 * total_reader / total_words, 1) if total_words else 0.0,
        "writer_only_paragraphs": flagged,
    }


def report(r):
    lines = [
        f"Words: {r['words']} | Paragraphs: {r['paragraphs']} | Sentences: {r['sentences']}",
        f"Writer words (I/me/my/we/our): {r['self_words']} ({r['self_per_100_words']} per 100 words)",
        f"Reader words (you/your): {r['reader_words']} ({r['reader_per_100_words']} per 100 words)",
        f"Sentences starting with I/we/my/our: {r['sentences_starting_with_self']} | starting with you: {r['sentences_starting_with_you']}",
    ]
    if r["writer_only_paragraphs"]:
        lines.append("Paragraphs about the writer only (25+ words, no 'you'):")
        for x in r["writer_only_paragraphs"]:
            lines.append(f"  #{x['paragraph']} ({x['self']} writer words): {x['preview']}...")
    else:
        lines.append("No long paragraph is writer-only.")
    return "\n".join(lines)


SAMPLE = """# My week

I started the week by cleaning my desk. I then wrote my plan and I sent it to my team so we could all review our goals before the long weekend began.

You can try the same thing. Your desk does not need to be perfect, and you will notice the difference quickly.

We shipped it. [link](https://example.com/x) `code I ignore`
"""


def selftest():
    r = analyse(SAMPLE)
    assert r["paragraphs"] == 4, r
    assert r["reader_words"] == 3, r
    assert r["self_words"] == 10, r
    assert r["sentences_starting_with_you"] == 2, r
    assert r["sentences_starting_with_self"] == 4, r
    assert len(r["writer_only_paragraphs"]) == 1 and r["writer_only_paragraphs"][0]["paragraph"] == 2, r
    assert analyse("")["words"] == 0
    print(report(r))
    print("selftest OK")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("file", nargs="?")
    ap.add_argument("--json", action="store_true")
    ap.add_argument("--selftest", action="store_true")
    a = ap.parse_args()
    if a.selftest:
        return selftest()
    if not a.file:
        ap.error("give a file path or use --selftest")
    with open(a.file, encoding="utf-8", errors="replace") as f:
        r = analyse(f.read())
    print(json.dumps(r, indent=2) if a.json else report(r))


if __name__ == "__main__":
    main()
