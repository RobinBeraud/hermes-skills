#!/usr/bin/env python3
"""Find new content ideas that are too close to things already published.

Inputs are plain text (one title per line) or CSV (a column named title, or the
first column). Standard library only. Never modifies the input files.
"""
import argparse
import csv
import io
import json
import re
import sys

STOP = set("""a an and are as at be been but by can do does for from get got had has have how i if in into is it its
just like make my no not of on or our so than that the their then there these they this to up us was we were what when
where which who why will with without you your yours about after all also any best better big do dont ever every first
good here more most new now one only other out over really some such take things thing top use using very way ways
want need via vs""".split())

KEEP_SHORT = {"ai", "seo", "ux", "ui", "pr", "tv", "3d"}


def stem(w):
    for suf in ("ingly", "ing", "edly", "ed", "ies", "es", "s", "ly"):
        if w.endswith(suf) and len(w) - len(suf) >= 3:
            if suf == "ies":
                return w[: -3] + "y"
            return w[: -len(suf)]
    return w


def tokens(text):
    text = text.lower().replace("'", "").replace("\u2019", "")
    words = re.findall(r"[a-z0-9]+", text)
    out = set()
    for w in words:
        if w in STOP:
            continue
        if len(w) < 3 and w not in KEEP_SHORT:
            continue
        out.add(stem(w))
    return out


def score(a, b):
    """Overlap score in 0..1: mix of Jaccard and containment of the smaller set."""
    if not a or not b:
        return 0.0
    inter = len(a & b)
    jac = inter / len(a | b)
    cont = inter / min(len(a), len(b))
    return round(0.5 * jac + 0.5 * cont, 2)


def read_titles(path, column=None):
    raw = sys.stdin.read() if path == "-" else open(path, encoding="utf-8-sig").read()
    return parse_titles(raw, column)


def parse_titles(raw, column=None):
    lines = [l for l in raw.splitlines() if l.strip()]
    if not lines:
        return []
    first = lines[0]
    looks_csv = "," in first and (column or re.search(r"(^|,)\s*\"?(title|titre|idea|name)\"?\s*(,|$)", first, re.I))
    if looks_csv:
        rows = list(csv.reader(io.StringIO("\n".join(lines))))
        header = [h.strip().lower() for h in rows[0]]
        idx = 0
        want = (column or "").lower()
        if want and want in header:
            idx = header.index(want)
        elif not want:
            for cand in ("title", "titre", "idea", "name"):
                if cand in header:
                    idx = header.index(cand)
                    break
        return [r[idx].strip() for r in rows[1:] if len(r) > idx and r[idx].strip()]
    out = []
    for l in lines:
        l = re.sub(r"^\s*(?:[-*+]|\d+[.)])\s+", "", l).strip()
        if l and not l.startswith("#"):
            out.append(l)
    return out


def compare(past, ideas, threshold):
    ptoks = [tokens(t) for t in past]
    itoks = [tokens(t) for t in ideas]
    vs_past, among = [], []
    for i, it in enumerate(itoks):
        for j, pt in enumerate(ptoks):
            s = score(it, pt)
            if s >= threshold:
                vs_past.append({"idea": ideas[i], "past": past[j], "score": s, "shared": sorted(it & pt)})
        for k in range(i + 1, len(itoks)):
            s = score(it, itoks[k])
            if s >= threshold:
                among.append({"idea": ideas[i], "other_idea": ideas[k], "score": s, "shared": sorted(it & itoks[k])})
    vs_past.sort(key=lambda r: -r["score"])
    among.sort(key=lambda r: -r["score"])
    flagged = {r["idea"] for r in vs_past}
    return vs_past, among, flagged


def label(s):
    return "very close" if s >= 0.75 else "close" if s >= 0.55 else "related"


def selftest():
    past = ["How to grow your newsletter list", "10 camera tips for beginners", "Why I quit posting every day"]
    ideas = ["Growing a newsletter list: how to", "Beginner camera tips", "My morning coffee routine", "Grow newsletter lists fast"]
    vp, am, fl = compare(past, ideas, 0.5)
    assert any(r["idea"].startswith("Growing") and r["past"].startswith("How to grow") and r["score"] >= 0.75 for r in vp), vp
    assert "Beginner camera tips" in fl, vp
    assert "My morning coffee routine" not in fl, vp
    assert any({r["idea"], r["other_idea"]} == {ideas[0], ideas[3]} for r in am), am
    assert tokens("The Dogs' toys") == tokens("dog toy") or tokens("dogs toys") == {"dog", "toy"}, tokens("dogs toys")
    assert parse_titles("title,date\nA post about cats,2026-01-01\n") == ["A post about cats"]
    assert parse_titles("- First idea\n2. Second idea\n# note\n") == ["First idea", "Second idea"]
    assert compare([], ["x one"], 0.5)[0] == []
    print("SELFTEST OK")


def main():
    ap = argparse.ArgumentParser(description="Flag new ideas that overlap with past titles or with each other.")
    ap.add_argument("past", nargs="?", help="file of past titles (txt or csv), '-' for stdin")
    ap.add_argument("ideas", nargs="?", help="file of new ideas (txt or csv)")
    ap.add_argument("--threshold", type=float, default=0.55, help="0..1, lower finds more (default 0.55)")
    ap.add_argument("--past-column", help="CSV column holding the titles")
    ap.add_argument("--ideas-column", help="CSV column holding the ideas")
    ap.add_argument("--json", action="store_true")
    ap.add_argument("--selftest", action="store_true")
    a = ap.parse_args()
    if a.selftest:
        selftest()
        return 0
    if not a.past or not a.ideas:
        ap.error("need a past-titles file and a new-ideas file")
    past = read_titles(a.past, a.past_column)
    ideas = read_titles(a.ideas, a.ideas_column)
    vp, am, fl = compare(past, ideas, a.threshold)
    if a.json:
        print(json.dumps({"past_count": len(past), "idea_count": len(ideas), "vs_past": vp, "among_ideas": am,
                          "clear_ideas": [i for i in ideas if i not in fl]}, indent=2, ensure_ascii=False))
    else:
        print(f"Checked {len(ideas)} idea(s) against {len(past)} past title(s), threshold {a.threshold}")
        for r in vp:
            print(f"[{label(r['score'])} {r['score']}] \"{r['idea']}\"  ~  past: \"{r['past']}\"  (shared: {', '.join(r['shared'])})")
        for r in am:
            print(f"[duplicate ideas {r['score']}] \"{r['idea']}\"  ~  \"{r['other_idea']}\"  (shared: {', '.join(r['shared'])})")
        clear = [i for i in ideas if i not in fl]
        print(f"Clear of past titles: {len(clear)} of {len(ideas)}")
        print(f"[{'REVIEW' if vp or am else 'OK'}] {len(vp)} overlap(s) with past titles, {len(am)} duplicate pair(s) among ideas")
    return 1 if (vp or am) else 0


if __name__ == "__main__":
    sys.exit(main())
