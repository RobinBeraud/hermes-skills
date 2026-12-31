#!/usr/bin/env python3
"""Count dashes used as punctuation (em dash, spaced hyphen, double hyphen) and semicolons in a draft.

Usage:
  dash_check.py DRAFT.md [--max-per-100 1.0] [--json]
  dash_check.py -            (read standard input)
  dash_check.py --selftest
Plain text or Markdown. Standard library only, no network.
Exit code 1 when the draft is flagged, 0 otherwise.
"""
import argparse, json, re, sys

# a dash used as punctuation: em dash, en dash with spaces, spaced hyphen, or double hyphen between words
DASH_RX = re.compile(r"\u2014|(?<=\s)\u2013(?=\s)|(?<=\S)\s-\s(?=\S)|(?<![-\w])--(?![-\w])|(?<=\w)--(?=\w)")
SEMI_RX = re.compile(r";")


def clean_lines(text):
    lines = text.replace("\r\n", "\n").splitlines()
    start = 0
    if lines and lines[0].strip() == "---":
        for i in range(1, len(lines)):
            if lines[i].strip() == "---":
                start = i + 1
                break
    out, in_code = [], False
    for i, line in enumerate(lines):
        if i < start or line.lstrip().startswith(">"):
            out.append("")
            continue
        if line.strip().startswith("```"):
            in_code = not in_code
            out.append("")
            continue
        if in_code or re.fullmatch(r"\s*([-*_])\1{2,}\s*", line):
            out.append("")
            continue
        line = re.sub(r"`[^`]*`", " ", line)
        line = re.sub(r"https?://\S+", " ", line)
        line = re.sub(r"\"[^\"\n]{0,200}\"", " ", line)   # quoted speech keeps its own punctuation
        line = re.sub(r"\u201c[^\u201d\n]{0,200}\u201d", " ", line)
        line = re.sub(r"^\s*#{1,6}\s", "", line)
        line = re.sub(r"^\s*[-*+]\s+", "", line)           # list bullet is not a dash
        out.append(line)
    return out


def sentences(line):
    return [s for s in re.split(r"(?<=[.!?])\s+", line.strip()) if s]


def analyse(text):
    res = {"words": 0, "dashes": 0, "semicolons": 0, "sentences": []}
    for n, line in enumerate(clean_lines(text), 1):
        res["words"] += len(re.findall(r"[A-Za-z0-9'\u2019]+", line))
        for s in sentences(line):
            d, sc = len(DASH_RX.findall(s)), len(SEMI_RX.findall(s))
            res["dashes"] += d
            res["semicolons"] += sc
            if d or sc:
                res["sentences"].append({"line": n, "dashes": d, "semicolons": sc, "text": s[:200]})
    return res


def verdict(res, max_per_100):
    w = max(res["words"], 1)
    dens = res["dashes"] * 100.0 / w
    stacked = [s for s in res["sentences"] if s["dashes"] >= 3]
    flagged = (dens > max_per_100 and res["dashes"] >= 3) or bool(stacked)
    return dens, flagged


def render(path, res, max_per_100):
    dens, flagged = verdict(res, max_per_100)
    head = "%s: %d words | %d dash(es) (%.1f/100 words) | %d semicolon(s)" % (path, res["words"], res["dashes"], dens, res["semicolons"])
    out = [head + (" | FLAGGED" if flagged else " | ok")]
    if flagged:
        for s in res["sentences"]:
            if not s["dashes"]:
                continue
            tag = "STACK" if s["dashes"] >= 3 else "PAIR" if s["dashes"] == 2 else "SINGLE"
            out.append('[%s] line %d: %s' % (tag, s["line"], s["text"]))
        out.append("[FIX] SINGLE: try a comma, a colon or a full stop. PAIR: try commas or parentheses. STACK: split into two sentences. Keep a few on purpose.")
    return "\n".join(out), flagged


def selftest():
    sample = ("# Title\n\nI tried it \u2014 and it worked \u2014 then I told everyone \u2014 twice.\n"
              "The plan - which was simple - changed. Nothing here; really.\n"
              "- bullet item stays quiet\n---\n"
              "> Quote \u2014 ignored.\n`a \u2014 b` and https://example.com/a--b stay quiet.\n"
              "Range 10\u201320 and well-known words and a state-of-the-art tool are fine.\n"
              "\"He said \u2014 wait\" is quoted.\n"
              "```\nx \u2014 y\n```\n")
    r = analyse(sample)
    assert r["dashes"] == 5, r          # 3 in first sentence, 2 in the second
    assert r["semicolons"] == 1, r
    dens, flagged = verdict(r, 1.0)
    assert flagged and dens > 1.0
    text, f = render("s.md", r, 1.0)
    assert "[STACK]" in text and "[PAIR]" in text, text
    calm = analyse("A short post about my week. It was fine, and I learned things. One thing \u2014 only one \u2014 surprised me.\n" + "More words here. " * 40)
    assert calm["dashes"] == 2 and not verdict(calm, 1.0)[1]
    assert analyse("Well -- maybe. Yes \u2013 no.")["dashes"] == 2
    assert analyse("Plain text with no marks.")["dashes"] == 0
    print("SELFTEST OK")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("draft", nargs="?")
    ap.add_argument("--max-per-100", type=float, default=1.0, help="dashes per 100 words before the draft is flagged (default 1.0)")
    ap.add_argument("--json", action="store_true")
    ap.add_argument("--selftest", action="store_true")
    a = ap.parse_args()
    if a.selftest:
        selftest()
        return 0
    if not a.draft:
        ap.error("give a draft file or '-'")
    text = sys.stdin.read() if a.draft == "-" else open(a.draft, encoding="utf-8").read()
    res = analyse(text)
    dens, flagged = verdict(res, a.max_per_100)
    if a.json:
        print(json.dumps({"dashes_per_100_words": round(dens, 2), "flagged": flagged, **res}, indent=2, ensure_ascii=False))
    else:
        print(render("stdin" if a.draft == "-" else a.draft, res, a.max_per_100)[0])
    return 1 if flagged else 0


if __name__ == "__main__":
    sys.exit(main())
