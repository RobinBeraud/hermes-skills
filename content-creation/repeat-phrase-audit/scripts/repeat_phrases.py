#!/usr/bin/env python3
"""Find phrases, openings and closings you repeat across several posts.

Usage:
  repeat_phrases.py FILE_OR_DIR [FILE_OR_DIR ...] [--min-posts 3] [--min-words 3]
                    [--max-words 6] [--top 15] [--json]
  repeat_phrases.py --selftest

Each .txt / .md file is one post. Only the standard library is used.
"""
import argparse
import json
import os
import re
import sys
from collections import Counter, defaultdict

STOP = set("""a an and are as at be but by for from has have i if in into is it its me my of on or our
so that the their them then there they this to was we were what when which who will with you your
not no do does did can could would should just very more most than also about up out over""".split())

WORD = re.compile(r"[A-Za-z0-9\u00C0-\u017F']+")


def load_posts(paths):
    posts = {}
    for p in paths:
        if os.path.isdir(p):
            for name in sorted(os.listdir(p)):
                if name.lower().endswith((".txt", ".md")):
                    full = os.path.join(p, name)
                    posts[full] = open(full, encoding="utf-8", errors="replace").read()
        elif os.path.isfile(p):
            posts[p] = open(p, encoding="utf-8", errors="replace").read()
        else:
            print(f"warning: not found: {p}", file=sys.stderr)
    return posts


def tokens(text):
    return [w.lower().strip("'") for w in WORD.findall(text)]


def sentences(text):
    text = re.sub(r"^#+\s*", "", text, flags=re.M)
    parts = re.split(r"(?<=[.!?])\s+|\n{2,}|\n", text)
    return [s.strip() for s in parts if s.strip()]


def ngram_report(posts, min_posts, min_words, max_words):
    seen = defaultdict(set)
    for name, text in posts.items():
        toks = tokens(text)
        for n in range(min_words, max_words + 1):
            for i in range(len(toks) - n + 1):
                g = tuple(toks[i:i + n])
                if all(w in STOP for w in g):
                    continue
                if g[0] in STOP and g[-1] in STOP and n <= 3:
                    continue
                seen[g].add(name)
    hits = {g: len(v) for g, v in seen.items() if len(v) >= min_posts}
    # keep only maximal phrases: drop a phrase contained in a longer one with the same post count
    out = []
    for g, c in sorted(hits.items(), key=lambda kv: (-len(kv[0]), -kv[1])):
        s = " ".join(g)
        if any(c == c2 and s in l for l, c2 in out):
            continue
        out.append((s, c))
    out.sort(key=lambda x: (-x[1], -len(x[0].split()), x[0]))
    return out


def edge_report(posts, which, words=3):
    c = defaultdict(set)
    for name, text in posts.items():
        sents = sentences(text)
        if not sents:
            continue
        s = sents[0] if which == "open" else sents[-1]
        t = tokens(s)
        if len(t) >= words:
            key = " ".join(t[:words]) if which == "open" else " ".join(t[-words:])
            c[key].add(name)
    return sorted(((k, len(v)) for k, v in c.items()), key=lambda x: (-x[1], x[0]))


def analyse(posts, min_posts, min_words, max_words, top):
    res = {
        "posts": len(posts),
        "min_posts": min_posts,
        "repeated_phrases": ngram_report(posts, min_posts, min_words, max_words)[:top],
        "repeated_openings": [x for x in edge_report(posts, "open") if x[1] >= min_posts][:top],
        "repeated_closings": [x for x in edge_report(posts, "close") if x[1] >= min_posts][:top],
    }
    return res


def render(res):
    lines = [f"Posts analysed: {res['posts']} (a phrase counts if it appears in at least {res['min_posts']} different posts)"]
    for key, title in (("repeated_phrases", "Phrases"), ("repeated_openings", "Opening words (first sentence)"),
                       ("repeated_closings", "Closing words (last sentence)")):
        lines.append(f"\n{title}:")
        if not res[key]:
            lines.append("  none found")
        for s, c in res[key]:
            lines.append(f'  {c}/{res["posts"]} posts  "{s}"')
    return "\n".join(lines)


def selftest():
    posts = {
        "a.md": "I'm excited to share my new guide. Here is what I learned about planning. At the end of the day, consistency wins. Let me know what you think!",
        "b.md": "I'm excited to share a fresh recipe. The pasta was easy. At the end of the day, simple food wins. Let me know what you think!",
        "c.md": "I'm excited to share a travel story. We went north by train. At the end of the day, the trip was worth it. Let me know what you think!",
        "d.md": "Unique post about gardening tools and soil. Nothing repeated here at all.",
    }
    res = analyse(posts, 3, 3, 6, 15)
    phrases = [p for p, _ in res["repeated_phrases"]]
    assert any("excited to share" in p for p in phrases), phrases
    assert any("end of the day" in p for p in phrases), phrases
    assert any("let me know what you think" in p for p in phrases), phrases
    assert ("i'm excited to", 3) in res["repeated_openings"], res["repeated_openings"]
    assert res["repeated_closings"] and res["repeated_closings"][0][1] == 3
    # a phrase present in only 2 posts must not appear at min_posts=3
    assert not any("gardening" in p for p in phrases)
    print(render(res))
    print("\nSELFTEST OK")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("paths", nargs="*")
    ap.add_argument("--min-posts", type=int, default=3)
    ap.add_argument("--min-words", type=int, default=3)
    ap.add_argument("--max-words", type=int, default=6)
    ap.add_argument("--top", type=int, default=15)
    ap.add_argument("--json", action="store_true")
    ap.add_argument("--selftest", action="store_true")
    a = ap.parse_args()
    if a.selftest:
        selftest()
        return
    if not a.paths:
        ap.error("give at least one file or folder")
    posts = load_posts(a.paths)
    if len(posts) < 2:
        print("Need at least 2 posts to compare.", file=sys.stderr)
        sys.exit(1)
    res = analyse(posts, min(a.min_posts, len(posts)), a.min_words, a.max_words, a.top)
    print(json.dumps(res, indent=2, ensure_ascii=False) if a.json else render(res))


if __name__ == "__main__":
    main()
