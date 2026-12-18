#!/usr/bin/env python3
"""Check the heading structure of a Markdown draft and print its outline.

Standard library only, no network.
Usage: heading_check.py FILE [--max-section-words 300] [--max-heading-words 12] [--json]
       heading_check.py --selftest
"""
import argparse
import json
import re
import sys
from collections import defaultdict

GENERIC = {
    "introduction", "intro", "overview", "conclusion", "summary", "misc",
    "miscellaneous", "other", "others", "more", "notes", "stuff", "details",
    "section", "untitled", "final thoughts", "thoughts", "background",
}
ATX = re.compile(r"^(#{1,6})(?:[ \t]+(.*?))?[ \t]*#*[ \t]*$")
FENCE = re.compile(r"^\s{0,3}(```|~~~)")


def words(s):
    s = re.sub(r"!?\[([^\]]*)\]\([^)]*\)", r"\1", s)
    s = re.sub(r"<[^>]+>", " ", s)
    return re.findall(r"[^\W_]+(?:['’][^\W_]+)?", s)


def parse(text):
    """Return (headings, preamble_words). heading = dict(line, level, text, words)."""
    heads = []
    pre = 0
    in_fence = False
    lines = text.splitlines()
    if lines and lines[0].strip() == "---":  # skip front matter
        for i in range(1, len(lines)):
            if lines[i].strip() == "---":
                lines = [""] * (i + 1) + lines[i + 1:]
                break
    for n, line in enumerate(lines, 1):
        if FENCE.match(line):
            in_fence = not in_fence
            continue
        if in_fence:
            continue
        m = ATX.match(line)
        if m:
            heads.append({"line": n, "level": len(m.group(1)),
                          "text": (m.group(2) or "").strip(), "words": 0})
            continue
        # setext headings: a text line followed by === or ---
        if n < len(lines) and line.strip() and re.match(r"^(=+|-+)\s*$", lines[n]) \
                and not re.match(r"^\s*[-*+]\s", line):
            heads.append({"line": n, "level": 1 if lines[n].strip()[0] == "=" else 2,
                          "text": line.strip(), "words": 0, "_skip_next": True})
            continue
        if heads and heads[-1].get("_skip_next") and heads[-1]["line"] == n - 1:
            continue
        w = len(words(line))
        if heads:
            heads[-1]["words"] += w
        else:
            pre += w
    return heads, pre


def check(text, max_section=300, max_heading=12):
    heads, pre = parse(text)
    out = []

    def add(level, line, msg):
        out.append({"level": level, "line": line, "message": msg})

    if not heads:
        add("FIX", 0, "no headings at all; add a title and section headings")
        return heads, pre, out
    h1 = [h for h in heads if h["level"] == 1]
    if not h1:
        add("WARN", 0, "no level-1 heading (the post title); many sites add it from the title field, so ignore this if yours does")
    elif len(h1) > 1:
        add("FIX", h1[1]["line"], f"{len(h1)} level-1 headings; a post should have one title (second one: '{h1[1]['text']}')")
    prev = None
    seen = defaultdict(list)
    for h in heads:
        t = h["text"]
        if not t:
            add("FIX", h["line"], "empty heading")
        if prev is not None and h["level"] > prev["level"] + 1:
            add("FIX", h["line"], f"level jumps from H{prev['level']} to H{h['level']} ('{t}'); do not skip a level")
        if prev is None and h["level"] > 2:
            add("WARN", h["line"], f"first heading is H{h['level']}; start with H1 or H2")
        if t:
            seen[re.sub(r"\W+", " ", t.lower()).strip()].append(h)
            nw = len(words(t))
            if nw > max_heading:
                add("WARN", h["line"], f"long heading ({nw} words): '{t}'")
            if t.rstrip().endswith("."):
                add("WARN", h["line"], f"heading ends with a full stop: '{t}'")
            letters = [c for c in t if c.isalpha()]
            if len(letters) > 6 and all(c.isupper() for c in letters):
                add("WARN", h["line"], f"heading is ALL CAPS, hard to read and sounds shouty: '{t}'")
            if re.sub(r"\W+", " ", t.lower()).strip() in GENERIC:
                add("WARN", h["line"], f"generic heading '{t}'; say what the section gives the reader")
        if h["words"] > max_section and h["level"] >= 1:
            add("WARN", h["line"], f"{h['words']} words under '{t}' before the next heading; consider splitting (limit {max_section})")
        prev = h
    for key, hs in seen.items():
        if len(hs) > 1:
            add("WARN", hs[1]["line"], f"duplicate heading '{hs[1]['text']}' (also on line {hs[0]['line']})")
    # a lone sub-heading under a parent
    for i, h in enumerate(heads):
        if h["level"] < 2 or h["level"] >= 6:
            continue
        child = h["level"] + 1
        kids = 0
        for nxt in heads[i + 1:]:
            if nxt["level"] <= h["level"]:
                break
            if nxt["level"] == child:
                kids += 1
        if kids == 1:
            add("WARN", h["line"], f"'{h['text']}' has only one H{child} below it; add another or merge it")
    if pre > max_section:
        add("WARN", 1, f"{pre} words before the first heading")
    out.sort(key=lambda d: (d["line"], d["level"]))
    return heads, pre, out


def render(path, heads, pre, problems):
    lines = [f"{path}: {len(heads)} headings"]
    lines.append("Outline:")
    for h in heads:
        lines.append(f"{'  ' * (h['level'] - 1)}H{h['level']} {h['text'] or '(empty)'}  [{h['words']} words, line {h['line']}]")
    for p in problems:
        loc = f"line {p['line']}: " if p["line"] else ""
        lines.append(f"[{p['level']}] {loc}{p['message']}")
    if not problems:
        lines.append("No problems found.")
    return "\n".join(lines)


BAD = """# My Trip Notes

# Another Title

Intro text here with a few words.

#### Packing

Some words.

## Overview

## Overview

## WHAT TO DO WHEN IT RAINS ALL DAY AND NOTHING WORKS.

### Only child

""" + ("word " * 320) + "\n"
GOOD = """# Pack light for a week

Why less is easier.

## Choose one bag

Pick a bag first.

### Backpack

Light.

### Carry-on

Rolling.

## Plan outfits

Mix and match.
"""


def selftest():
    _, _, bad = check(BAD)
    msgs = " | ".join(p["message"] for p in bad)
    needed = ["level-1 headings", "jumps from H1 to H4", "empty", "generic heading", "duplicate heading",
              "ALL CAPS", "full stop", "only one H3", "words under"]
    if "empty" not in msgs:
        # BAD has no empty heading unless '## Overview' blank; test it separately
        _, _, e = check("# T\n\n##\n\ntext\n")
        if not any("empty heading" in p["message"] for p in e):
            print("SELFTEST FAIL: empty heading not caught")
            return 1
        needed.remove("empty")
    missing = [n for n in needed if n not in msgs]
    if missing:
        print("SELFTEST FAIL: missed", missing)
        print(msgs)
        return 1
    _, _, good = check(GOOD)
    if good:
        print("SELFTEST FAIL: clean sample reported", good)
        return 1
    _, _, fm = check("---\ntitle: x\n---\n# T\n\n## A\ntext\n\n```\n# not a heading\n```\n\n## B\ntext\n")
    if fm:
        print("SELFTEST FAIL: front matter or code fence mishandled", fm)
        return 1
    print("SELFTEST OK")
    return 0


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("file", nargs="?")
    ap.add_argument("--max-section-words", type=int, default=300)
    ap.add_argument("--max-heading-words", type=int, default=12)
    ap.add_argument("--json", action="store_true")
    ap.add_argument("--selftest", action="store_true")
    a = ap.parse_args()
    if a.selftest:
        sys.exit(selftest())
    if not a.file:
        ap.error("a file name is required (or - for standard input)")
    text = sys.stdin.read() if a.file == "-" else open(a.file, encoding="utf-8", errors="replace").read()
    heads, pre, problems = check(text, a.max_section_words, a.max_heading_words)
    if a.json:
        print(json.dumps({"headings": [{k: v for k, v in h.items() if not k.startswith("_")} for h in heads],
                          "words_before_first_heading": pre, "problems": problems}, indent=2))
    else:
        print(render(a.file, heads, pre, problems))
    sys.exit(1 if any(p["level"] == "FIX" for p in problems) else 0)


if __name__ == "__main__":
    main()
