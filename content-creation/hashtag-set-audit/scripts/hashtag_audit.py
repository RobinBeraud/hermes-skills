#!/usr/bin/env python3
"""Audit the hashtags of a social post or a hashtag list. Standard library only.

Usage:
  hashtag_audit.py post.txt [--max 10] [--max-len 30] [--json]
  cat post.txt | hashtag_audit.py - 
  hashtag_audit.py --selftest
"""
import argparse, json, re, sys

TAG_RE = re.compile(r"(?<![\w&])#([^\W_]\w*)", re.UNICODE)


def extract(text):
    return [m.group(1) for m in TAG_RE.finditer(text)]


def stem(tag):
    t = tag.lower()
    if len(t) > 4 and t.endswith("ies"):
        return t[:-3] + "y"
    if len(t) > 3 and t.endswith("s") and not t.endswith("ss"):
        return t[:-1]
    return t


def audit(text, max_tags=10, max_len=30):
    tags = extract(text)
    issues = []
    seen = {}
    for t in tags:
        seen.setdefault(t.lower(), []).append(t)
    for k, v in seen.items():
        if len(v) > 1:
            issues.append({"level": "warn", "code": "duplicate",
                           "tags": v, "msg": "#%s used %d times; keep one." % (v[0], len(v))})
    groups = {}
    for k in seen:
        groups.setdefault(stem(k), []).append(k)
    for s, ks in groups.items():
        if len(ks) > 1:
            issues.append({"level": "info", "code": "near-duplicate", "tags": ks,
                           "msg": "Singular/plural twins: %s. Pick one." % ", ".join("#" + x for x in ks)})
    unique = list(seen)
    if len(unique) > max_tags:
        issues.append({"level": "warn", "code": "too-many", "tags": [],
                       "msg": "%d distinct hashtags, your limit is %d." % (len(unique), max_tags)})
    for k, v in seen.items():
        t = v[0]
        if len(t) > max_len:
            issues.append({"level": "warn", "code": "too-long", "tags": [t],
                           "msg": "#%s is %d characters (limit %d)." % (t, len(t), max_len)})
        if t.isdigit():
            issues.append({"level": "warn", "code": "digits-only", "tags": [t],
                           "msg": "#%s is only digits; many platforms do not treat it as a hashtag." % t})
        if len(t) >= 12 and t == t.lower() and t.isalpha():
            issues.append({"level": "info", "code": "no-camelcase", "tags": [t],
                           "msg": "#%s is long and all lowercase. CamelCase (#WordWord) is easier to read and to hear with a screen reader." % t})
    # position: hashtags in the middle of a sentence hurt screen readers
    body = TAG_RE.sub("", text).strip()
    lines = [l for l in text.splitlines() if l.strip()]
    if tags and body:
        last = lines[-1] if lines else ""
        only_tags_last = last.strip() and not TAG_RE.sub("", last).strip()
        if not only_tags_last:
            issues.append({"level": "info", "code": "placement", "tags": [],
                           "msg": "Hashtags are not grouped on a final line. Grouping them at the end keeps the text readable."})
    if not tags:
        issues.append({"level": "info", "code": "none", "tags": [], "msg": "No hashtags found."})
    return {"count": len(tags), "distinct": len(unique), "tags": tags, "issues": issues}


def render(res):
    out = ["Hashtags found: %d (distinct: %d)" % (res["count"], res["distinct"])]
    if not res["issues"]:
        out.append("OK: no issue found.")
    for i in res["issues"]:
        out.append("[%s] %s: %s" % (i["level"].upper(), i["code"], i["msg"]))
    return "\n".join(out)


def selftest():
    s = "Launching my new course today!\n\n#Marketing #marketing #podcast #podcasts #2024 #thisisaverylonghashtagwithoutcamelcase #SEO"
    r = audit(s, max_tags=4)
    codes = {i["code"] for i in r["issues"]}
    assert r["count"] == 7 and r["distinct"] == 6, r
    for c in ("duplicate", "near-duplicate", "too-many", "digits-only", "too-long", "no-camelcase"):
        assert c in codes, (c, codes)
    assert "placement" not in codes
    r2 = audit("Great #tips for you #now", max_tags=5)
    assert "placement" in {i["code"] for i in r2["issues"]}
    r3 = audit("Clean post.\n#One #Two", max_tags=5)
    assert r3["issues"] == [], r3
    assert extract("mail at-sign #ok & C# &#39;") == ["ok"], extract("mail at-sign #ok & C# &#39;")
    print("selftest OK")


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("file", nargs="?", help="text file, or - for stdin")
    p.add_argument("--max", type=int, default=10, dest="max_tags", help="max distinct hashtags (default 10)")
    p.add_argument("--max-len", type=int, default=30, help="max characters per hashtag (default 30)")
    p.add_argument("--json", action="store_true")
    p.add_argument("--selftest", action="store_true")
    a = p.parse_args()
    if a.selftest:
        return selftest()
    if not a.file:
        p.error("file required")
    text = sys.stdin.read() if a.file == "-" else open(a.file, encoding="utf-8").read()
    res = audit(text, a.max_tags, a.max_len)
    print(json.dumps(res, indent=2, ensure_ascii=False) if a.json else render(res))


if __name__ == "__main__":
    main()
