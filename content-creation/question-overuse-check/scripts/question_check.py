#!/usr/bin/env python3
"""Count questions in a draft and flag rhetorical-question habits.

Flags: too many questions per 100 words, runs of back-to-back questions,
paragraphs that open with a question, and a question immediately answered
by a very short sentence ("Why? Because ...").

Usage:
  question_check.py DRAFT.md [--max-per-100 1.5] [--json]
  question_check.py -            (read standard input)
  question_check.py --selftest
Plain text or Markdown. Standard library only, no network.
Exit code 1 when the draft is flagged, 0 otherwise.
"""
import argparse, json, re, sys


def clean_paragraphs(text):
    """Return a list of (first_line_number, text) paragraphs without code, quotes, links, headings."""
    lines = text.replace("\r\n", "\n").splitlines()
    start = 0
    if lines and lines[0].strip() == "---":
        for i in range(1, len(lines)):
            if lines[i].strip() == "---":
                start = i + 1
                break
    paras, cur, cur_start, in_code = [], [], None, False
    def flush():
        nonlocal cur, cur_start
        if cur:
            paras.append((cur_start, " ".join(cur)))
        cur, cur_start = [], None
    for i, line in enumerate(lines, 1):
        if i <= start:
            continue
        if line.strip().startswith("```"):
            in_code = not in_code
            flush()
            continue
        if in_code or line.lstrip().startswith(">") or re.match(r"^\s*#{1,6}\s", line) \
                or re.fullmatch(r"\s*([-*_])\1{2,}\s*", line) or not line.strip():
            flush()
            continue
        line = re.sub(r"`[^`]*`", " ", line)
        line = re.sub(r"https?://\S+", " ", line)
        line = re.sub(r"!?\[([^\]]*)\]\([^)]*\)", r"\1", line)
        line = re.sub(r"^\s*([-*+]|\d+[.)])\s+", "", line)
        line = re.sub(r"\"[^\"\n]{0,200}\"", " ", line)
        line = re.sub(r"\u201c[^\u201d\n]{0,200}\u201d", " ", line)
        if cur_start is None:
            cur_start = i
        cur.append(line.strip())
    flush()
    return paras


def split_sentences(par):
    return [s.strip() for s in re.split(r"(?<=[.!?])\s+", par) if s.strip()]


def analyse(text):
    res = {"words": 0, "questions": 0, "openers": [], "runs": [], "self_answers": [], "examples": []}
    for line_no, par in clean_paragraphs(text):
        sents = split_sentences(par)
        res["words"] += len(re.findall(r"[A-Za-z0-9'\u2019]+", par))
        run = []
        for idx, s in enumerate(sents):
            is_q = s.endswith("?")
            if is_q:
                res["questions"] += 1
                res["examples"].append({"line": line_no, "text": s[:160]})
                run.append(s)
                if idx == 0:
                    res["openers"].append({"line": line_no, "text": s[:160]})
                if idx + 1 < len(sents) and not sents[idx + 1].endswith("?") \
                        and len(re.findall(r"[A-Za-z0-9']+", sents[idx + 1])) <= 6:
                    res["self_answers"].append({"line": line_no, "text": (s + " " + sents[idx + 1])[:200]})
            else:
                if len(run) >= 2:
                    res["runs"].append({"line": line_no, "count": len(run), "text": " ".join(run)[:200]})
                run = []
        if len(run) >= 2:
            res["runs"].append({"line": line_no, "count": len(run), "text": " ".join(run)[:200]})
    return res


def verdict(res, max_per_100):
    dens = res["questions"] * 100.0 / max(res["words"], 1)
    flagged = (dens > max_per_100 and res["questions"] >= 3) or bool(res["runs"]) \
        or len(res["openers"]) >= 3 or len(res["self_answers"]) >= 2
    return dens, flagged


def render(path, res, max_per_100):
    dens, flagged = verdict(res, max_per_100)
    out = ["%s: %d words | %d question(s) (%.1f/100 words) | %s" % (
        path, res["words"], res["questions"], dens, "FLAGGED" if flagged else "ok")]
    if flagged:
        for r in res["runs"]:
            out.append("[RUN] line %d: %d questions in a row: %s" % (r["line"], r["count"], r["text"]))
        for o in res["openers"]:
            out.append("[OPENER] line %d: paragraph starts with a question: %s" % (o["line"], o["text"]))
        for a in res["self_answers"]:
            out.append("[SELF-ANSWER] line %d: %s" % (a["line"], a["text"]))
        out.append("[FIX] Keep the one or two questions that really pull the reader in. "
                   "Turn the others into statements, or merge a run of questions into one.")
    return "\n".join(out)


def selftest():
    calm = "I write every morning. It keeps my ideas fresh.\n\nWhat do I do when I am stuck? I take a walk and come back later. The next hour is easier."
    ok = analyse(calm)
    assert ok["questions"] == 1 and not verdict(ok, 1.5)[1], ok
    noisy = ("Ever felt stuck? Tired of the same old ideas? Want a fix?\n\n"
             "Why does it matter? Because readers leave. Who wants that?\n\n"
             "What if you could change it? You can.\n\nSo what now? Start today.")
    n = analyse(noisy)
    assert n["runs"] and n["runs"][0]["count"] == 3, n["runs"]
    assert len(n["openers"]) == 4, n["openers"]
    assert len(n["self_answers"]) >= 2, n["self_answers"]
    assert verdict(n, 1.5)[1]
    ignored = "```\nIs this code? Is it?\n```\n\n> Quote? Quote? Quote?\n\n## Is a heading a question?\n\nSee [why?](http://example.com/a?b=1) and `x?` and \"Really? Truly?\" said Sam.\n"
    assert analyse(ignored)["questions"] == 0, analyse(ignored)
    assert analyse("")["questions"] == 0
    print("SELFTEST OK")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("file", nargs="?")
    ap.add_argument("--max-per-100", type=float, default=1.5)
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
    dens, flagged = verdict(res, a.max_per_100)
    if a.json:
        res.update({"density_per_100": round(dens, 2), "flagged": flagged})
        print(json.dumps(res, indent=2))
    else:
        print(render("stdin" if a.file == "-" else a.file, res, a.max_per_100))
    return 1 if flagged else 0


if __name__ == "__main__":
    sys.exit(main())
