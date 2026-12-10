#!/usr/bin/env python3
"""Find the questions your audience keeps asking in comments, DMs or survey answers.

Usage:
  question_miner.py FILE [FILE ...] [--column NAME] [--min-group 2] [--top 10]
                    [--threshold 0.4] [--json]
  question_miner.py --selftest

FILE is a .txt (one comment per line) or a .csv (the comment text is read from
--column, or auto-detected from: comment, text, message, body, content, reply).
Standard library only. Nothing is sent over the network.
"""
import argparse
import csv
import json
import re
import sys
from collections import Counter

STOP = set("""a an and are as at be but by for from has have i if in into is it its me my of on or our
so that the their them then there they this to was we were what when which who will with you your
not no do does did can could would should just very more most than also about up out over how why
where whom whose please thanks thank hi hey hello really get got any some one im ive dont cant
want like need much many use using these those make""".split())

Q_START = re.compile(
    r"^(how|what|why|when|where|which|who|can|could|do|does|did|is|are|will|would|should|any tips|"
    r"has|have|am)\b", re.I)
COLUMNS = ("comment", "text", "message", "body", "content", "reply")
WORD = re.compile(r"[a-z0-9']+")


def stem(w):
    for suf in ("ing", "ers", "er", "es", "s", "ed"):
        if w.endswith(suf) and len(w) - len(suf) >= 4:
            return w[: -len(suf)]
    return w


def keywords(text):
    return frozenset(stem(w) for w in WORD.findall(text.lower()) if w not in STOP and len(w) > 2)


def split_sentences(text):
    parts = re.split(r"(?<=[.!?])\s+|\n+", text.strip())
    return [p.strip() for p in parts if p.strip()]


def extract_questions(comment):
    """Return the question sentences found in one comment."""
    out = []
    for s in split_sentences(comment):
        if s.endswith("?") or Q_START.match(s):
            out.append(s)
    return out


def load_comments(path, column=None):
    if path.lower().endswith(".csv"):
        with open(path, encoding="utf-8", errors="replace", newline="") as f:
            rows = list(csv.DictReader(f))
        if not rows:
            return []
        names = {k.lower(): k for k in rows[0].keys() if k}
        key = None
        if column:
            key = names.get(column.lower())
            if key is None:
                sys.exit(f"column '{column}' not found. Columns: {', '.join(rows[0].keys())}")
        else:
            for c in COLUMNS:
                if c in names:
                    key = names[c]
                    break
            if key is None:
                sys.exit(f"cannot guess the text column. Use --column. Columns: {', '.join(rows[0].keys())}")
        return [(r.get(key) or "").strip() for r in rows if (r.get(key) or "").strip()]
    with open(path, encoding="utf-8", errors="replace") as f:
        return [l.strip() for l in f if l.strip()]


def group_questions(questions, threshold=0.4):
    """Greedy grouping: a question joins the first group whose keywords overlap enough."""
    groups = []  # each: {"kw": Counter, "items": [str]}
    for q in questions:
        kw = keywords(q)
        if not kw:
            continue
        best, best_score = None, 0.0
        for g in groups:
            gk = g["core"]
            inter = len(kw & gk)
            small = min(len(kw), len(gk))
            score = inter / small if inter else 0.0
            # one shared word is enough only for short questions
            if inter < 2 and small > 3:
                score = 0.0
            # a word the group keeps repeating (its main topic) is a strong signal on its own
            top_word, top_count = g["kw"].most_common(1)[0]
            if top_count >= 2 and top_word in kw:
                score = max(score, 0.5)
            if score >= threshold and score > best_score:
                best, best_score = g, score
        if best is None:
            groups.append({"core": set(kw), "kw": Counter(kw), "items": [q]})
        else:
            best["items"].append(q)
            best["kw"].update(kw)
            best["core"] = {w for w, c in best["kw"].most_common(5)}
    return groups


def mine(comments, threshold=0.4):
    questions = []
    for c in comments:
        questions.extend(extract_questions(c))
    groups = group_questions(questions, threshold)
    groups.sort(key=lambda g: -len(g["items"]))
    return len(comments), questions, groups


def render(n_comments, questions, groups, min_group, top):
    lines = [f"Comments read: {n_comments}",
             f"Questions found: {len(questions)} ({len(questions) * 100 // max(n_comments, 1)}% of comments contain one)", ""]
    shown = [g for g in groups if len(g["items"]) >= min_group][:top]
    if not shown:
        lines.append(f"No theme reached {min_group} similar questions.")
    for i, g in enumerate(shown, 1):
        topic = ", ".join(w for w, _ in g["kw"].most_common(3))
        lines.append(f"{i}. [{len(g['items'])} questions] keywords: {topic}")
        for ex in g["items"][:3]:
            lines.append(f'     - "{ex}"')
    single = sum(1 for g in groups if len(g["items"]) < min_group)
    if single:
        lines.append(f"\n{single} one-off question(s) not shown (use --min-group 1 to list them).")
    return "\n".join(lines)


SAMPLE = [
    "Love this! What camera do you use for these videos?",
    "which camera are you filming with?",
    "Great tips. How do you edit your videos so fast?",
    "What app do you use to edit?",
    "How long does it take you to edit one video?",
    "Which camera is that? The quality is great",
    "Do you offer coaching? How much does it cost?",
    "How much is your coaching and what is included?",
    "Thanks for sharing, super useful.",
    "Where did you get that desk?",
]


def selftest():
    n, qs, groups = mine(SAMPLE)
    assert n == 10, n
    assert len(qs) == 10, len(qs)  # the thanks line is not a question
    top = groups[0]
    assert len(top["items"]) == 3 and "camera" in top["kw"], top
    assert any("edit" in g["kw"] for g in groups[1:]), "edit group missing"
    assert extract_questions("Nice video. Can you share the link?") == ["Can you share the link?"]
    print(render(n, qs, groups, 2, 10))
    print("\nselftest OK")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("files", nargs="*")
    ap.add_argument("--column")
    ap.add_argument("--min-group", type=int, default=2)
    ap.add_argument("--top", type=int, default=10)
    ap.add_argument("--threshold", type=float, default=0.4)
    ap.add_argument("--json", action="store_true")
    ap.add_argument("--selftest", action="store_true")
    a = ap.parse_args()
    if a.selftest:
        selftest()
        return
    if not a.files:
        ap.error("give at least one file, or use --selftest")
    comments = []
    for p in a.files:
        try:
            comments.extend(load_comments(p, a.column))
        except FileNotFoundError:
            sys.exit(f"file not found: {p}")
    n, qs, groups = mine(comments, a.threshold)
    if a.json:
        print(json.dumps({
            "comments": n, "questions": len(qs),
            "themes": [{"count": len(g["items"]), "keywords": [w for w, _ in g["kw"].most_common(3)],
                        "examples": g["items"][:3]} for g in groups if len(g["items"]) >= a.min_group][: a.top]},
            indent=2))
    else:
        print(render(n, qs, groups, a.min_group, a.top))


if __name__ == "__main__":
    main()
