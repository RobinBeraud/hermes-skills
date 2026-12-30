#!/usr/bin/env python3
"""Check whether a draft mixes contracted ("don't", "I'm") and full forms ("do not", "I am").

Usage:
  contraction_check.py DRAFT.md [--target auto|casual|formal] [--json]
  contraction_check.py -            (read standard input)
  contraction_check.py --selftest
Plain text or Markdown. Standard library only, no network.
Exit code 1 when the draft does not match the target tone, 0 otherwise.
"""
import argparse, json, re, sys

# full form (regex, lowercase) -> contraction suggestion
FULL_FORMS = {
    r"do not": "don't", r"does not": "doesn't", r"did not": "didn't", r"is not": "isn't",
    r"are not": "aren't", r"was not": "wasn't", r"were not": "weren't", r"have not": "haven't",
    r"has not": "hasn't", r"had not": "hadn't", r"will not": "won't", r"would not": "wouldn't",
    r"could not": "couldn't", r"should not": "shouldn't", r"cannot": "can't", r"can not": "can't",
    r"i am": "I'm", r"i will": "I'll", r"i have": "I've", r"i would": "I'd",
    r"you are": "you're", r"you will": "you'll", r"you have": "you've",
    r"we are": "we're", r"we will": "we'll", r"we have": "we've",
    r"they are": "they're", r"they will": "they'll", r"they have": "they've",
    r"he is": "he's", r"she is": "she's", r"it is": "it's", r"that is": "that's",
    r"there is": "there's", r"what is": "what's", r"let us": "let's",
}
FULL_RX = sorted(((re.compile(r"(?<![\w'])" + p.replace(" ", r"\s+") + r"(?![\w'])", re.I), s)
                  for p, s in FULL_FORMS.items()), key=lambda x: -len(x[0].pattern))

CONTRACTED_RX = re.compile(
    r"(?<![\w'])(?:\w+n't|i'm|i'll|i've|i'd|(?:you|we|they)'(?:re|ll|ve|d)|(?:he|she|it|that|there|what|here|who|let)'s|(?:he|she)'(?:ll|d)|it'll|that'll)(?![\w'])",
    re.I)

LOW, HIGH = 0.25, 0.75  # share of contracted forms: below LOW = formal, above HIGH = casual, between = mixed


def clean_lines(text):
    lines = text.replace("\u2019", "'").splitlines()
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
        if in_code:
            out.append("")
            continue
        line = re.sub(r"`[^`]*`", " ", line)
        line = re.sub(r"https?://\S+", " ", line)
        line = re.sub(r"(?<!\w)[#@]\w+", " ", line)
        line = re.sub(r"\"[^\"\n]{0,200}\"", " ", line)  # dialogue and quoted text keep their own voice
        out.append(re.sub(r"^\s*#{1,6}\s", "", line))
    return out


def analyse(text):
    res = {"words": 0, "contracted": [], "full": []}
    for n, line in enumerate(clean_lines(text), 1):
        res["words"] += len(re.findall(r"[A-Za-z0-9'-]+", line))
        for m in CONTRACTED_RX.finditer(line):
            res["contracted"].append({"line": n, "text": m.group(0), "context": line.strip()[:160]})
        taken = []
        for rx, sug in FULL_RX:
            for m in rx.finditer(line):
                if any(m.start() < e and m.end() > s for s, e in taken):
                    continue
                taken.append(m.span())
                res["full"].append({"line": n, "text": m.group(0), "suggest": sug, "context": line.strip()[:160]})
    res["full"].sort(key=lambda h: (h["line"], h["text"].lower()))
    return res


def verdict(res, target):
    c, f = len(res["contracted"]), len(res["full"])
    total = c + f
    share = c / total if total else None
    if share is None:
        return "none", share, False
    style = "casual" if share >= HIGH else "formal" if share <= LOW else "mixed"
    if target == "auto":
        bad = style == "mixed"
    else:
        bad = style != target
    return style, share, bad


def render(path, res, target):
    c, f = len(res["contracted"]), len(res["full"])
    style, share, bad = verdict(res, target)
    if style == "none":
        return "%s: %d words | no contractions and no expandable full forms found" % (path, res["words"]), False
    out = ["%s: %d words | %d contracted, %d full form(s) | %.0f%% contracted | reads as %s (target: %s)" % (
        path, res["words"], c, f, share * 100, style, target)]
    if bad:
        # list the forms that go against the wanted tone
        if target == "casual" or (target == "auto" and share >= 0.5):
            for h in res["full"]:
                out.append('[FULL] line %d: "%s" -> "%s" in: %s' % (h["line"], h["text"], h["suggest"], h["context"]))
            out.append("[FIX] pick the contracted voice: contract the %d full form(s) above, unless one is there for emphasis" % f)
        else:
            for h in res["contracted"]:
                out.append('[SHORT] line %d: "%s" in: %s' % (h["line"], h["text"], h["context"]))
            out.append("[FIX] pick the formal voice: write out the %d contraction(s) above" % c)
    return "\n".join(out), bad


def selftest():
    mixed = ("# Notes\n\nI don't plan every post. I am not a fan of rigid calendars.\n"
             "It's easy to start, but you cannot skip the review. We're done when it is clear.\n"
             "> Quote: do not touch, I am quoted.\n`do not` and https://example.com/do-not stay quiet.\n"
             "```\nI am code, do not flag\n```\n")
    r = analyse(mixed)
    assert len(r["contracted"]) == 3, r["contracted"]          # don't, It's, We're
    assert len(r["full"]) == 3, r["full"]                       # I am, cannot, it is
    style, share, bad = verdict(r, "auto")
    assert style == "mixed" and bad
    assert verdict(r, "casual")[2] and verdict(r, "formal")[2]
    text, flagged = render("mixed.md", r, "auto")
    assert flagged and "[FULL]" in text or "[SHORT]" in text
    casual = analyse("I don't know. It's fine, we'll see. You're right and that's it.\n")
    assert verdict(casual, "auto") == ("casual", 1.0, False) and not verdict(casual, "casual")[2] and verdict(casual, "formal")[2]
    formal = analyse("We do not know. It is fine, and we will see. You are right.\n")
    assert verdict(formal, "auto")[0] == "formal" and not verdict(formal, "formal")[2]
    # possessive 's and quoted dialogue must not count
    other = analyse('Alice\'s video is long. "I do not care," she said.\n')
    assert not other["contracted"] and not other["full"], other
    # curly apostrophes
    assert len(analyse("I don\u2019t mind.")["contracted"]) == 1
    assert verdict(analyse("Just words here."), "auto")[0] == "none"
    print("SELFTEST OK")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("draft", nargs="?")
    ap.add_argument("--target", choices=["auto", "casual", "formal"], default="auto")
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
    style, share, bad = verdict(res, a.target)
    if a.json:
        print(json.dumps({"style": style, "share_contracted": share, "target": a.target, "flagged": bad, **res}, indent=2))
    else:
        print(render("stdin" if a.draft == "-" else a.draft, res, a.target)[0])
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
