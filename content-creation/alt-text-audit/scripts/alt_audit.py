#!/usr/bin/env python3
"""Audit image alt text in Markdown and HTML files. Standard library only.

Usage:
  alt_audit.py PATH [PATH ...] [--json] [--max-len 125]
  alt_audit.py --selftest
PATH can be a file (.md, .markdown, .html, .htm) or a folder (scanned recursively).
Exit code: 0 = no problems, 1 = problems found, 2 = usage error.
"""
import argparse, json, os, re, sys
from html.parser import HTMLParser

MD_IMG = re.compile(r'!\[([^\]]*)\]\(([^)\s]+)(?:\s+"[^"]*")?\)')
FILE_LIKE = re.compile(r'^(img|image|dsc|screenshot|photo|pic|untitled|capture)?[-_ ]*\d*\.?(jpe?g|png|gif|webp|svg|heic)?$', re.I)
HAS_EXT = re.compile(r'\.(jpe?g|png|gif|webp|svg|heic)\b', re.I)
FILLER = re.compile(r'^\s*(image|picture|photo|graphic|screenshot|pic)\s+(of|showing)\b', re.I)
GENERIC = {"image", "photo", "picture", "pic", "img", "graphic", "screenshot", "banner", "thumbnail", "logo", "icon", "alt", "alt text"}


class ImgParser(HTMLParser):
    def __init__(self):
        super().__init__()
        self.found = []

    def handle_starttag(self, tag, attrs):
        if tag == "img":
            d = dict(attrs)
            self.found.append((self.getpos()[0], d.get("alt"), d.get("src") or "", d.get("role")))

    handle_startendtag = handle_starttag


def issues_for(alt, src, role, max_len):
    out = []
    if alt is None:
        return ["missing alt attribute"]
    a = alt.strip()
    if a == "":
        if role == "presentation":
            return []
        return ["empty alt (fine only if the image is purely decorative)"]
    if a.lower() in GENERIC:
        out.append("generic word, describe what is actually shown")
    elif HAS_EXT.search(a) or FILE_LIKE.match(a):
        out.append("looks like a file name")
    if FILLER.match(a):
        out.append("starts with 'image of / photo of', screen readers already say it is an image")
    if len(a) > max_len:
        out.append("long (%d chars, limit %d), move detail into the caption or text" % (len(a), max_len))
    if 0 < len(a) < 5 and a.lower() not in GENERIC:
        out.append("very short (%d chars)" % len(a))
    return out


def scan_text(text, kind, max_len):
    rows = []
    if kind == "html":
        p = ImgParser()
        p.feed(text)
        for line, alt, src, role in p.found:
            rows.append((line, src, alt, issues_for(alt, src, role, max_len)))
    else:
        for i, line in enumerate(text.splitlines(), 1):
            for m in MD_IMG.finditer(line):
                rows.append((i, m.group(2), m.group(1), issues_for(m.group(1), m.group(2), None, max_len)))
            # inline HTML images inside Markdown
            if "<img" in line.lower():
                p = ImgParser()
                p.feed(line)
                for _, alt, src, role in p.found:
                    rows.append((i, src, alt, issues_for(alt, src, role, max_len)))
    seen = {}
    for r in rows:
        if r[2] and r[2].strip():
            seen.setdefault(r[2].strip().lower(), []).append(r)
    for alt, lst in seen.items():
        if len(lst) > 1 and len({x[1] for x in lst}) > 1:
            for r in lst:
                r[3].append("same alt text used for different images")
    return rows


def collect(paths):
    exts = {".md": "md", ".markdown": "md", ".html": "html", ".htm": "html"}
    for p in paths:
        if os.path.isdir(p):
            for root, _, files in os.walk(p):
                for f in sorted(files):
                    e = os.path.splitext(f)[1].lower()
                    if e in exts:
                        yield os.path.join(root, f), exts[e]
        else:
            e = os.path.splitext(p)[1].lower()
            yield p, exts.get(e, "md")


def audit(paths, max_len):
    results = []
    for path, kind in collect(paths):
        try:
            with open(path, encoding="utf-8", errors="replace") as fh:
                text = fh.read()
        except OSError as e:
            print("cannot read %s: %s" % (path, e), file=sys.stderr)
            continue
        for line, src, alt, iss in scan_text(text, kind, max_len):
            results.append({"file": path, "line": line, "src": src, "alt": alt, "issues": iss})
    return results


def selftest():
    md = ('![](a.png)\n![IMG_2041.jpg](b.jpg)\n![Photo of a desk](c.jpg)\n'
          '![Hands typing a caption on a laptop next to a coffee](d.jpg)\n'
          '<img src="e.png">\n<img src="f.png" alt="" role="presentation">\n'
          '![Chart](g.png)\n![Launch day team](h.png)\n![Launch day team](i.png)\n')
    rows = scan_text(md, "md", 125)
    flagged = [r for r in rows if r[3]]
    assert len(rows) == 9, len(rows)
    assert len(flagged) == 6, [(r[0], r[3]) for r in rows]
    assert not [r for r in rows if r[1] == "d.jpg" and r[3]]
    assert not [r for r in rows if r[1] == "f.png" and r[3]]
    h = scan_text('<p><img src="x.png" alt="Founder holding a printed content calendar"></p>', "html", 125)
    assert h and not h[0][3]
    print("selftest OK")


def main():
    ap = argparse.ArgumentParser(description="Audit image alt text in Markdown/HTML files.")
    ap.add_argument("paths", nargs="*")
    ap.add_argument("--json", action="store_true")
    ap.add_argument("--max-len", type=int, default=125)
    ap.add_argument("--selftest", action="store_true")
    a = ap.parse_args()
    if a.selftest:
        selftest()
        return 0
    if not a.paths:
        ap.print_usage(sys.stderr)
        return 2
    res = audit(a.paths, a.max_len)
    bad = [r for r in res if r["issues"]]
    if a.json:
        print(json.dumps({"images": len(res), "flagged": len(bad), "results": bad}, indent=2, ensure_ascii=False))
    else:
        print("Images found: %d | Needing attention: %d" % (len(res), len(bad)))
        for r in bad:
            print("%s:%d  src=%s  alt=%r" % (r["file"], r["line"], r["src"], r["alt"]))
            for i in r["issues"]:
                print("    - " + i)
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
