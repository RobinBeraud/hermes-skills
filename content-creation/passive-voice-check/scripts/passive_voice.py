#!/usr/bin/env python3
"""Passive voice check for drafts (Markdown or plain text).

Finds sentences built as "be-verb + past participle" ("was shot", "has been
edited", "were not told"), says whether the doer is named ("by ...") and
reports the share of passive sentences. It is a rule-of-thumb detector, not
a grammar parser. Python 3 standard library only.
"""
import argparse
import json
import re
import sys

ABBREV = {"mr", "mrs", "ms", "dr", "prof", "st", "vs", "etc", "e.g", "i.e", "approx", "no"}

BE = r"(?:am|is|are|was|were|be|been|being|isn't|aren't|wasn't|weren't|isn’t|aren’t|wasn’t|weren’t)"
ADV = r"(?:\w+ly|not|never|also|just|still|already|often|always|only|then|now|soon|even|really|finally|once)"
IRREGULAR = (
    "made built done given taken seen shown written chosen driven eaten found "
    "known told said sent sold bought brought caught taught thought held kept "
    "left lost paid put read run set shot shut spent stolen struck sung swept "
    "thrown understood won worn begun broken forgotten hidden hit cut led met "
    "heard drawn grown gone fed felt got gotten laid let lent meant "
    "ridden risen rung sewn shaken split spread stuck torn woken bound blown "
    "dealt dug fought flown frozen hung hurt overtaken proven overlooked"
).split()
# Participles that usually behave as plain adjectives after "to be" (feelings, states).
ADJECTIVE_LIKE = set(
    "tired excited interested worried surprised pleased bored confused amazed "
    "annoyed scared married pleased prepared supposed used concerned involved "
    "limited related qualified experienced talented gifted advanced unexpected "
    "crowded detailed disappointed embarrassed exhausted frightened thrilled "
    "satisfied shocked stressed motivated inspired determined committed "
    "dedicated organized relaxed overwhelmed blessed ashamed gone done_ "
    "left_ lost_ set_ read_ run_ hit_ cut_ put_ let_ shut_ split_ spread_ "
    "hurt_ led_ bound_ stuck_ held_ got_".replace("_", "").split()
)
# A few words ending in -ed that are not verbs or are almost always adjectives.
NOT_PARTICIPLE = {"need", "speed", "feed", "seed", "bed", "red", "weed", "indeed",
                  "proceed", "exceed", "succeed", "hundred", "sacred", "naked", "wicked"}

PASSIVE_RE = re.compile(
    r"\b(?P<be>" + BE + r")\s+(?:(?:" + ADV + r")\s+)*(?P<pp>[a-z]+(?:ed|en)|"
    + "|".join(IRREGULAR) + r")\b(?P<tail>\s+by\b)?",
    re.I,
)


def prose_paragraphs(raw):
    """Return list of (start_line, text) for prose paragraphs only."""
    paras, cur, start = [], [], None
    in_code = in_front = False

    def flush():
        nonlocal cur, start
        if cur:
            paras.append((start, " ".join(cur)))
        cur, start = [], None

    for i, line in enumerate(raw.splitlines(), 1):
        s = line.strip()
        if i == 1 and s == "---":
            in_front = True
            continue
        if in_front:
            if s == "---":
                in_front = False
            continue
        if s.startswith("```"):
            in_code = not in_code
            flush()
            continue
        structural = re.match(r"^(#{1,6}\s|[-*+]\s|\d+[.)]\s|>|\||!\[|<)", s) or s in ("---", "***", "___")
        if in_code or not s or structural:
            flush()
            continue
        if start is None:
            start = i
        cur.append(s)
    flush()
    return paras


def split_sentences(text):
    text = re.sub(r"\s+", " ", text).strip()
    parts, buf = [], ""
    for tok in re.split(r"(?<=[.!?])\s+(?=[\"'(\[]?[A-Z0-9])", text):
        buf = (buf + " " + tok).strip() if buf else tok
        last = re.findall(r"([A-Za-z.]+)[.!?]$", buf)
        if last and last[0].lower().rstrip(".") in ABBREV:
            continue
        parts.append(buf)
        buf = ""
    if buf:
        parts.append(buf)
    return parts


def find_passive(sentence):
    """Return a dict describing the first passive construction, or None."""
    for m in PASSIVE_RE.finditer(sentence):
        pp = m.group("pp").lower()
        if pp in ADJECTIVE_LIKE or pp in NOT_PARTICIPLE:
            continue
        return {"phrase": sentence[m.start():m.end()].strip(),
                "agent": bool(m.group("tail"))}
    return None


def analyze(raw, share=0.25, min_sentences=8, max_flags=None):
    paras = prose_paragraphs(raw)
    total = 0
    items = []
    for start, text in paras:
        for s in split_sentences(text):
            if not re.search(r"[A-Za-z]", s):
                continue
            total += 1
            p = find_passive(s)
            if p:
                items.append({"line": start, "phrase": p["phrase"], "agent": p["agent"],
                              "sentence": s if len(s) <= 140 else s[:137] + "..."})
    n = len(items)
    pct = round(100 * n / total) if total else 0
    flags_share = bool(total >= min_sentences and total and n / total > share)
    return {"sentences": total, "paragraphs": len(paras), "passive": n,
            "percent": pct, "agentless": sum(1 for i in items if not i["agent"]),
            "share_flag": flags_share, "items": items}


def render(path, r):
    out = [f"{path}: {r['sentences']} sentences, {r['passive']} passive ({r['percent']}%), "
           f"{r['agentless']} without a named doer"]
    for i in r["items"]:
        kind = "BY" if i["agent"] else "NO-DOER"
        out.append(f'[{kind}] line {i["line"]}: "{i["phrase"]}"  <- {i["sentence"]}')
    if r["share_flag"]:
        out.append(f"[SHARE] {r['percent']}% of sentences are passive (more than the limit).")
    if r["items"] or r["share_flag"]:
        out.append(f"[FIX] {len(r['items'])} spot(s) to look at.")
    else:
        out.append("[OK] nothing flagged.")
    return "\n".join(out)


BAD = ("The video was filmed in one take. The audio was recorded by a friend. "
       "Mistakes were never mentioned. The thumbnail has been redesigned twice.\n\n"
       "Your questions are answered every Friday. The newsletter is sent by me.\n\n"
       "I was really tired after the shoot. The plan was not changed.\n")
GOOD = ("I filmed the video in one take. A friend recorded the audio. "
        "We never talked about the mistakes. I redesigned the thumbnail twice.\n\n"
        "I answer your questions every Friday. I send the newsletter myself. "
        "Dr. Lee was excited about the launch. The crowd was interested. We kept going.\n")


def selftest():
    r = analyze(BAD)
    assert r["passive"] == 7, r
    by = [i for i in r["items"] if i["agent"]]
    assert len(by) == 2, r
    assert r["agentless"] == 5, r
    assert r["share_flag"], r
    phrases = " | ".join(i["phrase"].lower() for i in r["items"])
    assert "was filmed" in phrases and "were never mentioned" in phrases and "been redesigned" in phrases, phrases
    # adjective-like participles are not flagged
    assert "tired" not in phrases, phrases
    g = analyze(GOOD)
    assert g["passive"] == 0 and not g["share_flag"], g
    # code blocks, front matter and headings are skipped
    md = "---\ntitle: x\n---\n# The page was made\n\n```\nit was done\n```\n\nI wrote it.\n"
    assert analyze(md)["passive"] == 0
    assert analyze("")["sentences"] == 0
    assert "[OK]" in render("x", g)
    assert find_passive("It was broken by the storm.")["agent"] is True
    print("selftest passed")


def main(argv=None):
    ap = argparse.ArgumentParser(description="Find passive-voice sentences in a draft.")
    ap.add_argument("file", nargs="?", help="text or Markdown file, or - for stdin")
    ap.add_argument("--share", type=float, default=0.25, help="passive share that triggers [SHARE] (default 0.25)")
    ap.add_argument("--min-sentences", type=int, default=8, help="minimum sentences before the share rule applies")
    ap.add_argument("--json", action="store_true", help="machine-readable output")
    ap.add_argument("--selftest", action="store_true", help="run built-in tests")
    a = ap.parse_args(argv)
    if a.selftest:
        selftest()
        return 0
    if not a.file:
        ap.error("give a file name, - for stdin, or --selftest")
    raw = sys.stdin.read() if a.file == "-" else open(a.file, encoding="utf-8", errors="replace").read()
    r = analyze(raw, a.share, a.min_sentences)
    print(json.dumps(r, indent=2, ensure_ascii=False) if a.json else render(a.file, r))
    return 1 if r["items"] else 0


if __name__ == "__main__":
    sys.exit(main())
