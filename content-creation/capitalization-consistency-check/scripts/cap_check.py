#!/usr/bin/env python3
"""Check a Markdown/plain-text draft for inconsistent capitalization.

Findings:
  [HEADINGS]  headings mix Title Case and sentence case
  [VARIANT]   the same word is written with different capitals mid-sentence
              (for example YouTube / Youtube / youtube)
  [PRONOUN]   a lowercase "i" used as the pronoun (i think, i'm)
  [LOWERCASE] a sentence or paragraph that starts with a lowercase word
  [LIST]      bullet items of one list mix capital and lowercase starts

Usage:
  cap_check.py DRAFT.md [--json]
  cap_check.py -            (read standard input)
  cap_check.py --selftest
Standard library only, no network. Exit code 1 when something is flagged.
"""
import argparse, json, re, sys
from collections import defaultdict

SMALL = set("a an the and but or nor for so yet on at to from by of in with as vs via per off up out into over onto than if is are be".split())
ABBREV = {"e.g", "i.e", "etc", "vs", "approx", "mr", "mrs", "ms", "dr", "st", "no", "fig", "cf", "ca"}
WORD = re.compile(r"[A-Za-z][A-Za-z0-9]*(?:['\u2019][A-Za-z]+)?")


def strip_inline(line):
    line = re.sub(r"`[^`]*`", " ", line)
    line = re.sub(r"https?://\S+", " ", line)
    line = re.sub(r"!?\[([^\]]*)\]\([^)]*\)", r"\1", line)
    line = re.sub(r"\"[^\"\n]{0,200}\"", " ", line)
    line = re.sub(r"\u201c[^\u201d\n]{0,200}\u201d", " ", line)
    return line


def parse(text):
    """Return (headings, blocks). headings: (line, text). blocks: dicts with line, text, kind, list."""
    lines = text.replace("\r\n", "\n").splitlines()
    start = 0
    if lines and lines[0].strip() == "---":
        for i in range(1, len(lines)):
            if lines[i].strip() == "---":
                start = i + 1
                break
    headings, blocks = [], []
    cur, cur_start, in_code, list_id, prev_list = [], None, False, 0, False

    def flush():
        nonlocal cur, cur_start
        if cur:
            blocks.append({"line": cur_start, "text": " ".join(cur), "kind": "para", "list": None})
        cur, cur_start = [], None

    for i, raw in enumerate(lines, 1):
        if i <= start:
            continue
        if raw.strip().startswith("```"):
            in_code = not in_code
            flush()
            prev_list = False
            continue
        if in_code:
            continue
        m = re.match(r"^\s{0,3}(#{1,6})\s+(.*?)\s*#*\s*$", raw)
        if m:
            flush()
            prev_list = False
            headings.append((i, strip_inline(m.group(2)).strip()))
            continue
        if not raw.strip() or raw.lstrip().startswith(">") or re.fullmatch(r"\s*([-*_])\1{2,}\s*", raw):
            flush()
            prev_list = False
            continue
        lm = re.match(r"^\s*([-*+]|\d+[.)])\s+(.*)$", raw)
        if lm:
            flush()
            if not prev_list:
                list_id += 1
            prev_list = True
            blocks.append({"line": i, "text": strip_inline(lm.group(2)).strip(), "kind": "item", "list": list_id})
            continue
        prev_list = False
        if cur_start is None:
            cur_start = i
        cur.append(strip_inline(raw).strip())
    flush()
    return headings, blocks


def is_acronym(w):
    return len(w) > 1 and w.isupper()


def heading_style(h):
    words = WORD.findall(h)
    if not words:
        return None
    cands = [w for w in words[1:] if w.lower() not in SMALL and not is_acronym(w) and len(w) > 1]
    if len(cands) < 2:
        return None
    caps = [w for w in cands if w[0].isupper()]
    if len(caps) == len(cands):
        return "title"
    if not caps:
        return "sentence"
    return None


def split_sentences(par):
    parts, buf = [], ""
    for tok in re.split(r"(?<=[.!?])\s+", par):
        prev = buf.rstrip().split(" ")[-1].rstrip(".").lower() if buf else ""
        if buf and buf.rstrip().endswith(".") and prev in ABBREV:
            buf += " " + tok
        else:
            if buf:
                parts.append(buf)
            buf = tok
    if buf:
        parts.append(buf)
    return [p.strip() for p in parts if p.strip()]


def analyse(text):
    headings, blocks = parse(text)
    res = {"words": 0, "headings": {"title": [], "sentence": []}, "variants": [],
           "pronoun": [], "lowercase": [], "lists": []}
    for ln, h in headings:
        st = heading_style(h)
        if st:
            res["headings"][st].append({"line": ln, "text": h[:120]})
    forms = defaultdict(lambda: defaultdict(list))
    items = defaultdict(list)
    for b in blocks:
        text = b["text"]
        res["words"] += len(WORD.findall(text))
        if b["kind"] == "item":
            m = WORD.match(text)
            if m:
                items[b["list"]].append((b["line"], m.group(0)))
        for si, s in enumerate(split_sentences(text)):
            first = WORD.match(s)
            # list items are judged as a group (see [LIST]); other sentences one by one
            if first and first.start() == 0 and (b["kind"] != "item" or si > 0):
                w = first.group(0)
                if w == w.lower() and w != "i" and not re.match(r"^i['\u2019]", w):
                    res["lowercase"].append({"line": b["line"], "text": s[:100]})
            for k, m in enumerate(WORD.finditer(s)):
                w = m.group(0)
                before = s[:m.start()].rstrip()
                after = s[m.end():m.end() + 1]
                if re.fullmatch(r"i(['\u2019][a-z]+)?", w) and after not in (".", ")"):
                    res["pronoun"].append({"line": b["line"], "text": s[:100]})
                    continue
                at_start = k == 0 or before.endswith((":", ";", "(", "\u2014", "-", "\u2013"))
                if at_start or len(w) < 3 or "'" in w or "\u2019" in w:
                    continue
                forms[w.lower()][w].append(b["line"])
    for low, fs in forms.items():
        if len(fs) >= 2:
            listing = sorted(fs.items(), key=lambda kv: -len(kv[1]))
            res["variants"].append({"word": low, "forms": [
                {"form": f, "count": len(l), "first_line": l[0]} for f, l in listing]})
    res["variants"].sort(key=lambda v: v["word"])
    for lid, its in items.items():
        up = [x for x in its if x[1][0].isupper()]
        lo = [x for x in its if x[1][0].islower() and not any(c.isupper() for c in x[1])]
        if up and lo and len(its) >= 3:
            res["lists"].append({"first_line": its[0][0], "capital": len(up), "lowercase": len(lo)})
    return res


def flagged(res):
    h = res["headings"]
    return bool((h["title"] and h["sentence"]) or res["variants"] or res["pronoun"]
                or res["lowercase"] or res["lists"])


def render(path, res):
    fl = flagged(res)
    out = ["%s: %d words | %s" % (path, res["words"], "FLAGGED" if fl else "ok")]
    h = res["headings"]
    if h["title"] and h["sentence"]:
        out.append("[HEADINGS] %d in Title Case, %d in sentence case. Title Case: %s | sentence case: %s" % (
            len(h["title"]), len(h["sentence"]),
            "; ".join("line %d \"%s\"" % (x["line"], x["text"]) for x in h["title"][:3]),
            "; ".join("line %d \"%s\"" % (x["line"], x["text"]) for x in h["sentence"][:3])))
    for v in res["variants"]:
        out.append("[VARIANT] \"%s\" written as %s" % (v["word"], ", ".join(
            "%s (%dx, first on line %d)" % (f["form"], f["count"], f["first_line"]) for f in v["forms"])))
    for p in res["pronoun"]:
        out.append("[PRONOUN] line %d: %s" % (p["line"], p["text"]))
    for p in res["lowercase"]:
        out.append("[LOWERCASE] line %d: %s" % (p["line"], p["text"]))
    for l in res["lists"]:
        out.append("[LIST] list starting on line %d: %d items start with a capital, %d with a lowercase letter" % (
            l["first_line"], l["capital"], l["lowercase"]))
    if fl:
        out.append("[FIX] Pick one style per draft and apply it everywhere. Brand names may have one official "
                   "spelling: confirm it with the author before changing.")
    return "\n".join(out)


def selftest():
    calm = ("# Why I write every morning\n\n## Three small habits\n\n"
            "I write at dawn. It works for me. I use YouTube for research.\n\n- Start small\n- Keep going\n- Share it\n")
    r = analyse(calm)
    assert not flagged(r), render("calm", r)
    bad = ("# How To Grow Your Channel Fast\n\n## Why consistency matters more\n\n"
           "I love YouTube. Later I said Youtube is great and youtube is big. i think so.\n\n"
           "we start today. Then it ends. and then? Fine.\n\n- Plan it\n- film it\n- Edit it\n")
    r = analyse(bad)
    assert r["headings"]["title"] and r["headings"]["sentence"], r["headings"]
    assert any(v["word"] == "youtube" and len(v["forms"]) == 3 for v in r["variants"]), r["variants"]
    assert len(r["pronoun"]) == 1, r["pronoun"]
    assert len(r["lowercase"]) >= 2, r["lowercase"]
    assert r["lists"] and r["lists"][0]["lowercase"] == 1, r["lists"]
    assert flagged(r)
    ign = ("```\ni think youtube Youtube\n```\n\n> i think\n\n"
           "See [youtube](http://example.com/youtube) and `i` and \"i think\" said Sam. "
           "Use tags, e.g. this one, i.e. no flag. It cost 5 i.e. five.\n")
    r = analyse(ign)
    assert not flagged(r), render("ign", r)
    assert not flagged(analyse(""))
    print("SELFTEST OK")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("file", nargs="?")
    ap.add_argument("--json", action="store_true")
    ap.add_argument("--selftest", action="store_true")
    a = ap.parse_args()
    if a.selftest:
        selftest()
        return 0
    if not a.file:
        ap.error("give a file name or - for standard input")
    text = sys.stdin.read() if a.file == "-" else open(a.file, encoding="utf-8", errors="replace").read()
    res = analyse(text)
    if a.json:
        res["flagged"] = flagged(res)
        print(json.dumps(res, indent=2))
    else:
        print(render("stdin" if a.file == "-" else a.file, res))
    return 1 if flagged(res) else 0


if __name__ == "__main__":
    sys.exit(main())
