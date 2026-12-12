#!/usr/bin/env python3
"""Check that a numbered promise in a title ("7 tips") matches the body.

Usage:
  promise_count.py post.md [--title "7 Ways to ..."] [--json]
  promise_count.py --selftest
Standard library only.
"""
import argparse, json, re, sys

WORDS = {"two":2,"three":3,"four":4,"five":5,"six":6,"seven":7,"eight":8,"nine":9,
         "ten":10,"eleven":11,"twelve":12,"fifteen":15,"twenty":20,"thirty":30,"fifty":50}
NOUNS = ("tips|ways|steps|reasons|mistakes|ideas|lessons|things|hacks|habits|tools|rules|"
         "secrets|questions|examples|signs|myths|tricks|strategies|takeaways|points|facts|"
         "mistakes|templates|prompts|hooks|formats|principles|methods|tactics|lessons|apps|books")
PROMISE = re.compile(r"\b(\d{1,3}|" + "|".join(WORDS) + r")\s+(?:[\w'’-]+\s+){0,3}?(" + NOUNS + r")\b", re.I)
TOP = re.compile(r"\btop\s+(\d{1,3})\b", re.I)
NUM_ITEM = re.compile(r"^\s{0,3}(\d{1,3})[.)]\s+\S")
NUM_HEAD = re.compile(r"^#{2,4}\s*(?:\w+\s+)?#?(\d{1,3})\s*[.):\-–]?\s+\S")
LABEL = re.compile(r"^\W{0,4}(?:tip|step|reason|mistake|idea|lesson|rule|way|secret|hack|habit|tool|myth|sign)\s*#?(\d{1,3})\b", re.I)


def find_promise(title):
    m = TOP.search(title)
    if m:
        return int(m.group(1)), m.group(0)
    m = PROMISE.search(title)
    if m:
        w = m.group(1).lower()
        return (int(w) if w.isdigit() else WORDS[w]), m.group(0)
    return None, None


def sequences(lines, rx):
    """Group matches into runs; a run restarts when the number goes back to 1."""
    runs, cur = [], []
    for i, ln in enumerate(lines, 1):
        m = rx.match(ln)
        if not m:
            continue
        n = int(m.group(1))
        if n == 1 and cur:
            runs.append(cur); cur = []
        cur.append((n, i))
    if cur:
        runs.append(cur)
    return runs


def analyse(text, title=None):
    lines = text.splitlines()
    if title is None:
        for ln in lines:
            if ln.strip():
                title = ln.strip().lstrip("#").strip()
                break
        title = title or ""
    n, phrase = find_promise(title)
    out = {"title": title, "promised": n, "phrase": phrase, "candidates": [], "verdict": None, "notes": []}
    if n is None:
        out["verdict"] = "NO_PROMISE"
        return out
    skip = 1 if lines and lines[0].lstrip("#").strip() == title else 0
    body = lines[skip:]
    for kind, rx in (("numbered list", NUM_ITEM), ("numbered headings", NUM_HEAD), ("labelled items", LABEL)):
        for run in sequences(body, rx):
            nums = [x for x, _ in run]
            gaps = [x for x in range(1, max(nums) + 1) if x not in nums]
            out["candidates"].append({"kind": kind, "count": len(run), "highest": max(nums),
                                      "first_line": run[0][1] + skip,
                                      "missing_numbers": gaps,
                                      "duplicates": sorted({x for x in nums if nums.count(x) > 1})})
    if not out["candidates"]:
        out["verdict"] = "CANNOT_COUNT"
        out["notes"].append("No numbered list, numbered headings or 'Tip 1' labels found; count by hand.")
        return out
    if any(c["count"] == n and c["highest"] == n and not c["duplicates"] for c in out["candidates"]):
        out["verdict"] = "MATCH"
    else:
        out["verdict"] = "MISMATCH"
        best = max(out["candidates"], key=lambda c: (c["count"] >= 2, -abs(c["count"] - n)))
        d = best["count"] - n
        out["notes"].append(f"Title promises {n}; closest structure ({best['kind']}, line {best['first_line']}) has {best['count']}"
                            f" ({'+' if d > 0 else ''}{d}). Fix the title or the list.")
        if best["missing_numbers"]:
            out["notes"].append(f"Numbers skipped in that list: {best['missing_numbers']}")
        if best["duplicates"]:
            out["notes"].append(f"Numbers used twice: {best['duplicates']}")
    return out


def selftest():
    good = "# 3 Tips for Better Hooks\n\nIntro.\n\n## 1. Start late\ntext\n## 2. Cut intros\ntext\n## 3. Ask a question\n"
    assert analyse(good)["verdict"] == "MATCH"
    bad = "# Five Ways to Plan\n\n1. One\n2. Two\n3. Three\n4. Four\n"
    r = analyse(bad); assert r["verdict"] == "MISMATCH" and r["candidates"][0]["count"] == 4, r
    skip = "# 4 Reasons to Post\n\n1. A\n2. B\n4. D\n5. E\n"
    r = analyse(skip); assert r["verdict"] == "MISMATCH" and r["candidates"][0]["missing_numbers"] == [3], r
    assert analyse("# Why I stopped posting daily\n\nText")["verdict"] == "NO_PROMISE"
    assert analyse("# Top 10 Free Tools\n\nSome prose only.")["verdict"] == "CANNOT_COUNT"
    lab = "# 2 Mistakes\n\nTip 1: a\nTip 2: b\n"
    assert analyse(lab)["verdict"] == "MATCH"
    assert analyse("Body only\n1. a\n2. b\n", title="2 simple ideas")["verdict"] == "MATCH"
    print("selftest OK")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("file", nargs="?")
    ap.add_argument("--title")
    ap.add_argument("--json", action="store_true")
    ap.add_argument("--selftest", action="store_true")
    a = ap.parse_args()
    if a.selftest:
        return selftest()
    if not a.file:
        ap.error("file required")
    with open(a.file, encoding="utf-8") as f:
        r = analyse(f.read(), a.title)
    if a.json:
        print(json.dumps(r, indent=2, ensure_ascii=False))
    else:
        print(f"Title: {r['title']}")
        print(f"Promise: {r['phrase'] or 'none found'}")
        for c in r["candidates"]:
            print(f"  found {c['count']} item(s) as {c['kind']} (line {c['first_line']})")
        print(f"Verdict: {r['verdict']}")
        for n in r["notes"]:
            print(f"  - {n}")
    sys.exit(0 if r["verdict"] in ("MATCH", "NO_PROMISE") else 1)


if __name__ == "__main__":
    main()
