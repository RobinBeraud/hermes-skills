#!/usr/bin/env python3
"""Check the links in a post: vague anchor text, broken Markdown links, repeats.

Works on Markdown, simple HTML or plain text. Standard library only, no network.
Usage: link_check.py FILE [--max-density 6] [--json]
       link_check.py --selftest
"""
import argparse
import json
import re
import sys
from collections import defaultdict

VAGUE = {
    "click here", "here", "this link", "link", "this", "read more", "more",
    "learn more", "check it out", "this post", "this article", "this page",
    "see this", "find out more", "go here", "visit", "website", "this video",
}
SHORTENERS = ("bit.ly", "tinyurl.com", "t.co", "goo.gl", "ow.ly", "is.gd", "buff.ly", "rebrand.ly")

MD_LINK = re.compile(r"(?<!!)\[([^\]]*)\]\(\s*([^)\s]*)[^)]*\)")
MD_IMG_LINK = re.compile(r"\[\s*!\[([^\]]*)\]\([^)]*\)\s*\]\(\s*([^)\s]*)[^)]*\)")
MD_BROKEN = re.compile(r"\[[^\]]+\]\s+\((?:https?://|/)[^)]*\)")
HTML_LINK = re.compile(r"<a\s[^>]*?href\s*=\s*[\"']([^\"']*)[\"'][^>]*>(.*?)</a>", re.I | re.S)
BARE_URL = re.compile(r"https?://[^\s)>\]\"']+")


def strip_tags(s):
    return re.sub(r"<[^>]+>", "", s).strip()


def find_links(text):
    """Return list of (line, anchor_text, url, kind)."""
    links = []
    taken = []
    for rx, kind in ((MD_IMG_LINK, "image"), (MD_LINK, "md")):
        for m in rx.finditer(text):
            if any(a <= m.start() < b for a, b in taken):
                continue
            taken.append((m.start(), m.end()))
            anchor = m.group(1).strip()
            links.append((text.count("\n", 0, m.start()) + 1, anchor, m.group(2), kind))
    for m in HTML_LINK.finditer(text):
        taken.append((m.start(), m.end()))
        inner = m.group(2)
        kind = "html"
        anchor = strip_tags(inner)
        if not anchor and re.search(r"<img\b", inner, re.I):
            alt = re.search(r"alt\s*=\s*[\"']([^\"']*)[\"']", inner, re.I)
            anchor = alt.group(1).strip() if alt else ""
            kind = "image"
        links.append((text.count("\n", 0, m.start()) + 1, anchor, m.group(1), kind))
    for m in BARE_URL.finditer(text):
        if any(a <= m.start() < b for a, b in taken):
            continue
        links.append((text.count("\n", 0, m.start()) + 1, m.group(0), m.group(0), "bare"))
    links.sort(key=lambda x: x[0])
    return links


def word_count(text):
    text = re.sub(r"https?://\S+", " ", text)
    return len(re.findall(r"[A-Za-z0-9\u00C0-\u024F'-]+", text))


def analyse(text, max_density=6.0):
    issues = []
    links = find_links(text)
    for m in MD_BROKEN.finditer(text):
        line = text.count("\n", 0, m.start()) + 1
        issues.append((line, "FIX", "space between ] and ( so the link will not work: " + m.group(0)[:60]))
    by_anchor = defaultdict(set)
    by_url = defaultdict(list)
    for line, anchor, url, kind in links:
        low = re.sub(r"[^\w\s]", "", anchor.lower()).strip()
        if kind == "bare":
            if len(anchor) > 40:
                issues.append((line, "WARN", "long bare URL shown as text; give it a short descriptive label"))
        elif not anchor:
            what = "image link without alt text" if kind == "image" else "empty link text"
            issues.append((line, "FIX", what + " (" + url[:40] + "); screen readers say just 'link'"))
        elif low in VAGUE:
            issues.append((line, "FIX", "vague link text '%s'; say where the link goes" % anchor))
        elif re.match(r"https?://", anchor):
            issues.append((line, "WARN", "link text is a raw URL; use words that describe the target"))
        elif len(low.split()) > 12:
            issues.append((line, "WARN", "link text is %d words; keep it to a short phrase" % len(low.split())))
        if kind != "bare" and (url in ("", "#") or url.lower() in ("url", "link", "todo", "tbd")):
            issues.append((line, "FIX", "placeholder or empty destination '%s'" % url))
        if url.startswith("http://"):
            issues.append((line, "WARN", "plain http:// link; check whether an https:// version exists: " + url[:50]))
        host = re.sub(r"^https?://", "", url).split("/")[0].lower()
        if host in SHORTENERS:
            issues.append((line, "WARN", "shortened link hides its destination (%s); readers may not trust it" % host))
        if anchor and kind != "bare":
            by_anchor[low].add(url)
        by_url[url].append((line, anchor))
    for low, urls in by_anchor.items():
        if low and len(urls) > 1:
            issues.append((0, "FIX", "same link text '%s' leads to %d different pages" % (low, len(urls))))
    for url, uses in by_url.items():
        if url and url != "#" and len(uses) > 2:
            issues.append((uses[2][0], "WARN", "same page linked %d times; link it once or twice" % len(uses)))
    words = word_count(text)
    if words >= 50 and links:
        density = len(links) * 100.0 / words
        if density > max_density:
            issues.append((0, "WARN", "%.1f links per 100 words (limit %.1f); too many links dilute each one" % (density, max_density)))
    issues.sort(key=lambda x: (x[0], x[1]))
    return links, words, issues


def report(path, text, max_density, as_json):
    links, words, issues = analyse(text, max_density)
    if as_json:
        print(json.dumps({"links": len(links), "words": words,
                          "issues": [{"line": l, "level": v, "message": m} for l, v, m in issues]}, indent=2))
    else:
        print("%s: %d links, %d words" % (path, len(links), words))
        for line, level, msg in issues:
            print("[%s] %s%s" % (level, ("line %d: " % line) if line else "", msg))
        if not issues:
            print("OK")
    return 1 if any(v == "FIX" for _, v, _ in issues) else 0


SAMPLE = """# Weekend editing tips

Want the full guide? [Click here](https://example.com/guide) to read it.
My gear list is [here](https://example.com/gear) and also [here](https://example.org/other).
See [this broken one] (https://example.com/oops) too.
Free preset: [](https://example.com/preset)
Short link: [my template](https://bit.ly/abc123) and [old page](http://example.com/old).
Raw: https://example.com/a/very/long/path/that/goes/on/and/on/forever/and/ever
[Editing basics](https://example.com/basics) [Editing basics](https://example.com/basics) [more on basics](https://example.com/basics)
"""

CLEAN = """# Notes

Our [beginner editing guide](https://example.com/guide) explains cuts, music and export
settings in plain language, and the [gear list](https://example.com/gear) shows what I use.
The article has enough ordinary words around the links so the density stays low, which is
the point of this tiny clean sample used to prove that good writing passes without trouble.
"""


def selftest():
    _, _, issues = analyse(SAMPLE)
    msgs = " | ".join(m for _, _, m in issues)
    expect = ["vague link text 'Click here'", "vague link text 'here'", "different pages",
              "space between", "empty link text", "shortened link", "plain http://",
              "long bare URL", "linked 3 times"]
    missing = [e for e in expect if e not in msgs]
    if missing:
        print("SELFTEST FAILED, missing:", missing)
        print(msgs)
        return 1
    _, _, clean_issues = analyse(CLEAN)
    if clean_issues:
        print("SELFTEST FAILED, clean sample flagged:", clean_issues)
        return 1
    _, _, h = analyse('<p><a href="https://example.com/x"><img src="a.png"></a> and <a href="https://example.com/y">read more</a></p>')
    hm = " | ".join(m for _, _, m in h)
    if "image link without alt" not in hm or "vague link text 'read more'" not in hm:
        print("SELFTEST FAILED on HTML:", hm)
        return 1
    print("SELFTEST OK (%d issues found in the bad sample, 0 in the clean sample)" % len(issues))
    return 0


def main():
    ap = argparse.ArgumentParser(description="Check link text quality in a Markdown, HTML or text file.")
    ap.add_argument("file", nargs="?", help="file to check, or - for stdin")
    ap.add_argument("--max-density", type=float, default=6.0, help="links per 100 words before a warning (default 6)")
    ap.add_argument("--json", action="store_true", help="print JSON instead of text")
    ap.add_argument("--selftest", action="store_true", help="run built-in tests")
    a = ap.parse_args()
    if a.selftest:
        return selftest()
    if not a.file:
        ap.error("give a file or use --selftest")
    text = sys.stdin.read() if a.file == "-" else open(a.file, encoding="utf-8", errors="replace").read()
    return report(a.file, text, a.max_density, a.json)


if __name__ == "__main__":
    sys.exit(main())
