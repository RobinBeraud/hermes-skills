#!/usr/bin/env python3
"""utm_links.py - build and audit UTM-tagged links (standard library only).

Commands:
  build  INPUT.csv [-o OUT.csv]   add utm_* parameters to each row's url
  audit  INPUT (csv or txt)       check already-tagged links for naming problems
  --selftest                      run built-in checks
Input CSV columns: url, source, medium, campaign  (optional: content, term)
"""
import argparse, csv, re, sys
from urllib.parse import urlsplit, urlunsplit, parse_qsl, urlencode

UTM_KEYS = ["source", "medium", "campaign", "content", "term"]


def clean(value):
    """lowercase, trim, spaces and underscores -> hyphens, drop odd characters"""
    v = (value or "").strip().lower()
    v = re.sub(r"[\s_]+", "-", v)
    v = re.sub(r"[^a-z0-9\-.]", "", v)
    return re.sub(r"-{2,}", "-", v).strip("-")


def tag_url(url, fields):
    """Return (tagged_url, problems). Existing query params and #anchor are kept."""
    problems = []
    url = (url or "").strip()
    parts = urlsplit(url)
    if parts.scheme not in ("http", "https") or not parts.netloc:
        return "", ["url must start with http:// or https://"]
    for k in ("source", "medium", "campaign"):
        if not clean(fields.get(k)):
            problems.append("missing " + k)
    if problems:
        return "", problems
    query = parse_qsl(parts.query, keep_blank_values=True)
    existing = {k for k, _ in query}
    kept = [(k, v) for k, v in query if not k.startswith("utm_")]
    if any(k.startswith("utm_") for k in existing):
        problems.append("link already had utm_ parameters, they were replaced")
    for k in UTM_KEYS:
        val = clean(fields.get(k))
        if val:
            kept.append(("utm_" + k, val))
    new = urlunsplit((parts.scheme, parts.netloc, parts.path, urlencode(kept), parts.fragment))
    return new, problems


def build(path, out):
    rows_out, seen = [], {}
    with open(path, newline="", encoding="utf-8-sig") as fh:
        reader = csv.DictReader(fh)
        reader.fieldnames = [(n or "").strip().lower() for n in reader.fieldnames or []]
        if "url" not in reader.fieldnames:
            sys.exit("error: the CSV needs a 'url' column")
        for i, row in enumerate(reader, start=2):
            tagged, problems = tag_url(row.get("url"), row)
            if tagged:
                if tagged in seen:
                    problems.append("duplicate of line %d" % seen[tagged])
                else:
                    seen[tagged] = i
            rows_out.append({"line": i, "tagged_url": tagged, "notes": "; ".join(problems)})
    w = csv.DictWriter(out, fieldnames=["line", "tagged_url", "notes"])
    w.writeheader()
    w.writerows(rows_out)
    bad = sum(1 for r in rows_out if not r["tagged_url"])
    print("%d rows, %d could not be built" % (len(rows_out), bad), file=sys.stderr)
    return rows_out


def audit_urls(urls):
    """Find naming drift across tagged links. Returns list of messages."""
    values = {k: {} for k in UTM_KEYS}
    msgs = []
    for u in urls:
        u = u.strip()
        if not u:
            continue
        q = dict(parse_qsl(urlsplit(u).query))
        found = [k for k in q if k.startswith("utm_")]
        if not found:
            msgs.append("no utm parameters: " + u)
            continue
        for k in ("source", "medium", "campaign"):
            if "utm_" + k not in q:
                msgs.append("missing utm_%s: %s" % (k, u))
        for k in UTM_KEYS:
            v = q.get("utm_" + k)
            if v:
                values[k].setdefault(v, 0)
                values[k][v] += 1
    for k, vals in values.items():
        groups = {}
        for v in vals:
            groups.setdefault(re.sub(r"[\s_\-]+", "", v.lower()), []).append(v)
        for variants in groups.values():
            if len(variants) > 1:
                msgs.append("utm_%s spelled several ways (analytics will split them): %s"
                            % (k, ", ".join(sorted(variants))))
        for v in vals:
            if v != v.lower():
                msgs.append("utm_%s has capital letters: %s" % (k, v))
    return msgs


def audit(path):
    urls = []
    with open(path, encoding="utf-8-sig") as fh:
        text = fh.read()
    for line in text.splitlines():
        m = re.findall(r"https?://\S+", line)
        urls.extend(x.strip(",;\"'") for x in m)
    msgs = audit_urls(urls)
    print("%d links checked" % len(urls))
    for m in msgs:
        print("- " + m)
    if not msgs:
        print("No problems found.")
    return msgs


def selftest():
    t, p = tag_url("https://example.com/post?ref=a#top",
                   {"source": "Insta gram", "medium": "Social", "campaign": "Spring_Launch"})
    assert t == "https://example.com/post?ref=a&utm_source=insta-gram&utm_medium=social&utm_campaign=spring-launch#top", t
    t, p = tag_url("ftp://x", {})
    assert not t and p
    t, p = tag_url("https://example.com", {"source": "x", "medium": "", "campaign": "c"})
    assert not t and "missing medium" in p
    t, p = tag_url("https://example.com/?utm_source=old", {"source": "x", "medium": "m", "campaign": "c"})
    assert t.count("utm_source") == 1 and p
    m = audit_urls(["https://example.com/?utm_source=Instagram&utm_medium=social&utm_campaign=a",
                    "https://example.com/?utm_source=instagram&utm_medium=social&utm_campaign=a",
                    "https://example.com/plain"])
    assert any("spelled several ways" in x for x in m) and any("capital" in x for x in m) and any("no utm" in x for x in m), m
    print("selftest OK")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--selftest", action="store_true")
    sub = ap.add_subparsers(dest="cmd")
    b = sub.add_parser("build"); b.add_argument("input"); b.add_argument("-o", "--output")
    a = sub.add_parser("audit"); a.add_argument("input")
    args = ap.parse_args()
    if args.selftest:
        return selftest()
    if args.cmd == "build":
        if args.output:
            with open(args.output, "w", newline="", encoding="utf-8") as fh:
                build(args.input, fh)
        else:
            build(args.input, sys.stdout)
    elif args.cmd == "audit":
        audit(args.input)
    else:
        ap.print_help()


if __name__ == "__main__":
    main()
