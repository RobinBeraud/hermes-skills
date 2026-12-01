#!/usr/bin/env python3
"""Build a simple writing-style fingerprint from your past posts, then compare a new draft to it.

Usage:
  voice_check.py profile post1.txt post2.txt ... -o voice.json
  voice_check.py check draft.txt --profile voice.json [--avoid "game-changer,unlock"]
  voice_check.py --selftest
Standard library only. Measures habits, not quality: it cannot judge whether a draft is good.
"""
import argparse, json, re, statistics, sys, tempfile, os

EMOJI = re.compile("[\U0001F300-\U0001FAFF\u2600-\u27BF]")
SENT = re.compile(r"(?<=[.!?])\s+|\n+")
WORD = re.compile(r"[A-Za-z']+")

def sentences(text):
    return [s.strip() for s in SENT.split(text) if len(WORD.findall(s)) > 0]

def metrics(text):
    sents = sentences(text)
    words = WORD.findall(text)
    n_words = max(len(words), 1)
    lens = [len(WORD.findall(s)) for s in sents] or [0]
    per100 = lambda c: round(100.0 * c / n_words, 2)
    return {
        "words": len(words),
        "avg_sentence_words": round(statistics.mean(lens), 1),
        "long_sentence_share": round(sum(1 for l in lens if l > 25) / len(lens), 2),
        "questions_per_100w": per100(text.count("?")),
        "exclaims_per_100w": per100(text.count("!")),
        "emoji_per_100w": per100(len(EMOJI.findall(text))),
        "em_dashes_per_100w": per100(text.count("\u2014")),
        "first_person_per_100w": per100(sum(1 for w in words if w.lower() in ("i", "my", "me", "i'm", "i've"))),
        "you_per_100w": per100(sum(1 for w in words if w.lower() in ("you", "your", "you're"))),
        "hashtags_per_100w": per100(len(re.findall(r"(?<!\w)#\w+", text))),
    }

def read(p):
    with open(p, encoding="utf-8", errors="replace") as f:
        return f.read()

def build_profile(paths):
    texts = [read(p) for p in paths]
    all_m = [metrics(t) for t in texts]
    prof = {"samples": len(texts), "total_words": sum(m["words"] for m in all_m), "metrics": {}}
    for k in all_m[0]:
        if k == "words":
            continue
        vals = [m[k] for m in all_m]
        prof["metrics"][k] = {"mean": round(statistics.mean(vals), 2),
                              "spread": round(statistics.pstdev(vals), 2)}
    return prof

def compare(draft_text, prof, avoid):
    m = metrics(draft_text)
    findings = []
    for k, ref in prof["metrics"].items():
        tol = max(ref["spread"] * 2, 0.35 * ref["mean"], 0.5 if "per_100w" in k else 3)
        diff = m[k] - ref["mean"]
        if abs(diff) > tol:
            findings.append("%s: draft %s vs your usual %s (%s)" % (k, m[k], ref["mean"], "higher" if diff > 0 else "lower"))
    low = draft_text.lower()
    hits = []
    for phrase in avoid:
        phrase = phrase.strip().lower()
        if phrase:
            c = len(re.findall(r"(?<!\w)" + re.escape(phrase) + r"(?!\w)", low))
            if c:
                hits.append((phrase, c))
    return m, findings, hits

def selftest():
    a = "I tried a new way to edit. It took me ten minutes. Short and simple. Do you want the steps?"
    b = "I wrote this on a train. You can copy the idea. It is small. Does it work for you?"
    c = "Unlock the ultimate game-changer \u2014 this revolutionary framework, which leverages synergies across multiple dimensions of your holistic workflow, will transform everything!!! \U0001F680\U0001F680"
    d = tempfile.mkdtemp()
    pa, pb, pc = (os.path.join(d, n) for n in ("a.txt", "b.txt", "c.txt"))
    for p, t in ((pa, a), (pb, b), (pc, c)):
        open(p, "w").write(t)
    prof = build_profile([pa, pb])
    m, findings, hits = compare(c, prof, ["game-changer", "unlock"])
    assert findings, "expected style differences"
    assert {h[0] for h in hits} == {"game-changer", "unlock"}, hits
    m2, f2, h2 = compare(b, prof, ["game-changer"])
    assert not f2 and not h2, (f2, h2)
    print("selftest OK: off-voice draft flagged (%d findings, %d avoided phrases); in-voice draft clean" % (len(findings), len(hits)))

def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--selftest", action="store_true")
    sub = ap.add_subparsers(dest="cmd")
    p = sub.add_parser("profile"); p.add_argument("files", nargs="+"); p.add_argument("-o", "--out", default="voice.json")
    c = sub.add_parser("check"); c.add_argument("draft"); c.add_argument("--profile", required=True); c.add_argument("--avoid", default="")
    a = ap.parse_args()
    if a.selftest:
        return selftest()
    if a.cmd == "profile":
        prof = build_profile(a.files)
        json.dump(prof, open(a.out, "w"), indent=2)
        print("Profile from %d samples (%d words) saved to %s" % (prof["samples"], prof["total_words"], a.out))
        if prof["total_words"] < 600:
            print("Warning: under 600 words of samples, the profile will be noisy.")
    elif a.cmd == "check":
        prof = json.load(open(a.profile))
        m, findings, hits = compare(read(a.draft), prof, a.avoid.split(","))
        print("Draft: %d words, %s words/sentence on average" % (m["words"], m["avg_sentence_words"]))
        print("Differences from your usual style:" if findings else "No habit differs much from your samples.")
        for f in findings: print(" -", f)
        if hits:
            print("Phrases you wanted to avoid:")
            for ph, n in hits: print(" - '%s' x%d" % (ph, n))
    else:
        ap.print_help()

if __name__ == "__main__":
    main()
