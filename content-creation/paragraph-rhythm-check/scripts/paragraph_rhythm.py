#!/usr/bin/env python3
"""Paragraph and sentence rhythm check for drafts (Markdown or plain text).

Reports walls of text, runs of same-length sentences and long runs of
one-line paragraphs. Python 3 standard library only.
"""
import argparse
import json
import re
import statistics
import sys

ABBREV = {"mr", "mrs", "ms", "dr", "prof", "st", "vs", "etc", "e.g", "i.e", "approx", "no"}


def strip_text(raw):
    """Return list of (line_number, text) for prose lines only."""
    out = []
    in_code = False
    in_front = False
    for i, line in enumerate(raw.splitlines(), 1):
        s = line.rstrip()
        if i == 1 and s.strip() == "---":
            in_front = True
            continue
        if in_front:
            if s.strip() == "---":
                in_front = False
            continue
        if s.strip().startswith("```"):
            in_code = not in_code
            continue
        if in_code:
            out.append((i, ""))
            continue
        out.append((i, s))
    return out


def is_structural(line):
    t = line.strip()
    return bool(re.match(r"^(#{1,6}\s|[-*+]\s|\d+[.)]\s|>|\||!\[|<)", t)) or t in ("---", "***", "___")


def paragraphs(lines):
    """Group consecutive prose lines into paragraphs: (start_line, text)."""
    paras, cur, start = [], [], None
    for n, l in lines:
        if not l.strip() or is_structural(l):
            if cur:
                paras.append((start, " ".join(cur)))
                cur, start = [], None
            continue
        if start is None:
            start = n
        cur.append(l.strip())
    if cur:
        paras.append((start, " ".join(cur)))
    return paras


def sentences(text):
    text = re.sub(r"\s+", " ", text).strip()
    parts = re.split(r"(?<=[.!?])[\"')\]]*\s+(?=[\"'(\[]?[A-Z0-9])", text)
    merged = []
    for p in parts:
        if merged:
            last = merged[-1].rstrip(".").split(" ")[-1].lower().strip("(\"'")
            if merged[-1].endswith(".") and last in ABBREV:
                merged[-1] += " " + p
                continue
        merged.append(p)
    return [m for m in merged if re.search(r"\w", m)]


def wc(text):
    return len(re.findall(r"[\w'’-]+", text))


def analyse(raw, max_words, max_sentences, flat_run, short_run):
    lines = strip_text(raw)
    paras = paragraphs(lines)
    report = {"paragraphs": len(paras), "walls": [], "flat_runs": [], "short_runs": [],
              "total_words": 0, "avg_sentence_words": 0.0, "sentence_stdev": 0.0}
    all_sent_lens = []
    para_info = []
    for start, text in paras:
        sents = sentences(text)
        lens = [wc(s) for s in sents]
        words = sum(lens)
        report["total_words"] += words
        all_sent_lens.extend(lens)
        para_info.append((start, words, len(sents), lens, text))
        if words > max_words or len(sents) > max_sentences:
            report["walls"].append({"line": start, "words": words, "sentences": len(sents),
                                    "start": text[:60]})
    # runs of one-sentence paragraphs
    run = []
    for info in para_info + [(None, 0, 99, [], "")]:
        if info[2] == 1 and info[1] <= 12:
            run.append(info)
        else:
            if len(run) >= short_run:
                report["short_runs"].append({"line": run[0][0], "paragraphs": len(run)})
            run = []
    # runs of similar-length sentences (within 3 words of the first of the run)
    flat = []
    for start, words, n, lens, text in para_info:
        i = 0
        while i < len(lens):
            j = i
            while j + 1 < len(lens) and abs(lens[j + 1] - lens[i]) <= 3 and lens[i] >= 6:
                j += 1
            if j - i + 1 >= flat_run:
                flat.append({"line": start, "sentences": j - i + 1,
                             "words_each": f"{min(lens[i:j+1])}-{max(lens[i:j+1])}"})
            i = j + 1
    report["flat_runs"] = flat
    if all_sent_lens:
        report["avg_sentence_words"] = round(statistics.mean(all_sent_lens), 1)
        report["sentence_stdev"] = round(statistics.pstdev(all_sent_lens), 1)
    report["sentences"] = len(all_sent_lens)
    return report


def render(path, r):
    out = [f"{path}: {r['total_words']} words, {r['paragraphs']} paragraphs, "
           f"{r['sentences']} sentences, avg {r['avg_sentence_words']} words/sentence "
           f"(spread {r['sentence_stdev']})"]
    for w in r["walls"]:
        out.append(f"[WALL] line {w['line']}: {w['words']} words, {w['sentences']} sentences: \"{w['start']}...\"")
    for f in r["flat_runs"]:
        out.append(f"[FLAT] line {f['line']}: {f['sentences']} sentences in a row of {f['words_each']} words")
    for s in r["short_runs"]:
        out.append(f"[STACCATO] line {s['line']}: {s['paragraphs']} one-line paragraphs in a row")
    problems = len(r["walls"]) + len(r["flat_runs"]) + len(r["short_runs"])
    if problems == 0:
        out.append("OK: no layout or rhythm problems found.")
    else:
        out.append(f"[FIX] {problems} spot(s) to look at.")
    return "\n".join(out), problems


SAMPLE = """# Sample post

I started batch filming last spring and it changed how my weeks feel. Before that I filmed whenever I had an idea and most ideas died in my notes app. Then I picked one afternoon a week and filmed everything in one go. The lighting stayed the same for every clip. My desk stayed the same too. I stopped wasting time on setup and started wasting less energy on decisions. Editing got faster because every clip looked like the others. I also found that planning the titles first meant fewer retakes. My batch day now has a checklist and a timer and a snack plan.

Short.

Really.

Yes.

Now the plan works. Some weeks it fails, and I skip a video, and that is fine.
"""


def selftest():
    r = analyse(SAMPLE, 120, 6, 4, 3)
    text, problems = render("selftest", r)
    print(text)
    assert r["walls"], "expected a wall of text"
    assert r["short_runs"], "expected a staccato run"
    assert problems >= 2
    clean = "# T\n\nOne idea here, short and clear.\n\nA second paragraph follows. It has two sentences of different length, which is nice to read.\n"
    r2 = analyse(clean, 120, 6, 4, 3)
    assert render("clean", r2)[1] == 0, r2
    assert sentences("Dr. Smith met Mr. Jones. They talked.") == ["Dr. Smith met Mr. Jones.", "They talked."]
    print("selftest passed")


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("file", nargs="?", help="draft file, or - for stdin")
    ap.add_argument("--max-words", type=int, default=120, help="words per paragraph before WALL (default 120)")
    ap.add_argument("--max-sentences", type=int, default=6, help="sentences per paragraph before WALL (default 6)")
    ap.add_argument("--flat-run", type=int, default=4, help="similar-length sentences in a row before FLAT (default 4)")
    ap.add_argument("--short-run", type=int, default=3, help="one-line paragraphs in a row before STACCATO (default 3)")
    ap.add_argument("--json", action="store_true")
    ap.add_argument("--selftest", action="store_true")
    a = ap.parse_args()
    if a.selftest:
        selftest()
        return 0
    if not a.file:
        ap.error("give a file or --selftest")
    raw = sys.stdin.read() if a.file == "-" else open(a.file, encoding="utf-8").read()
    r = analyse(raw, a.max_words, a.max_sentences, a.flat_run, a.short_run)
    text, problems = render(a.file, r)
    print(json.dumps(r, indent=2) if a.json else text)
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main())
