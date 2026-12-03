#!/usr/bin/env python3
"""Audit the calls to action (CTAs) in drafts: how many, what kind, where, how clear.

Usage:
  python3 cta_audit.py draft.txt            # one post, or several separated by a line of ---
  cat draft.txt | python3 cta_audit.py -
  python3 cta_audit.py draft.txt --json
  python3 cta_audit.py --selftest
Standard library only. English and French phrases.
"""
import argparse
import json
import re
import sys

# kind -> list of regex patterns (matched case-insensitively on one sentence/line)
KINDS = {
    "comment": [r"\bcomment (below|with|your)\b", r"\bdrop (a|your) (comment|thought|answer)", r"\breply (to this|below|with)\b",
                r"\btell me\b", r"\blet me know\b", r"\bwhat do you think\b", r"\bwhat about you\b", r"\bhave you ever\b",
                r"\bdites?[- ]moi\b", r"\bcommentez\b", r"\bqu'en pensez[- ]vous\b", r"\bpartagez votre avis\b"],
    "follow": [r"\bfollow\b", r"\bsubscribe\b", r"\bhit the bell\b", r"\bjoin (the|my|our) (newsletter|community|list|channel)\b",
               r"\babonnez[- ]vous\b", r"\bsuivez\b", r"\brejoignez\b"],
    "share": [r"\bshare (this|it)\b", r"\brepost\b", r"\bsend (this|it) to\b", r"\btag (a|someone|your)\b", r"\bsave (this|it)\b",
              r"\bpartagez\b", r"\benvoyez (ceci|ça|ca) à\b", r"\bsauvegardez\b"],
    "click": [r"\blink in (my )?(bio|comments?|description)\b", r"\bclick\b", r"\bread (more|the full|on)\b", r"\bwatch (the|my|it|now)\b",
              r"\bdownload\b", r"\bcheck (it|this|that) out\b", r"\bsee (the|my) (link|post|video)\b", r"\bvisit\b",
              r"\blien en (bio|commentaire)\b", r"\bcliquez\b", r"\btéléchargez\b", r"\blisez\b", r"\bregardez\b"],
    "buy": [r"\bbuy\b", r"\border (now|today|yours)\b", r"\bget (yours|started|access|the (course|guide|template|ebook))\b",
            r"\bsign up\b", r"\bregister\b", r"\buse (code|the code)\b", r"\bgrab (it|yours|the)\b", r"\bpre-?order\b",
            r"\bachetez\b", r"\binscrivez[- ]vous\b", r"\bcommandez\b", r"\bprofitez\b"],
    "book": [r"\bbook (a|your|an) ", r"\bschedule (a|your)\b", r"\breserve\b", r"\bdm me\b", r"\bmessage me\b", r"\bemail me\b",
             r"\bget in touch\b", r"\breach out\b", r"\bcontact me\b", r"\bréservez\b", r"\bécrivez[- ]moi\b", r"\bcontactez[- ]moi\b"],
}

# generic asks that do not tell the reader what to do or why
VAGUE = [r"\bcheck (it|this|that) out\b", r"\blet me know\b", r"\bthoughts\?", r"\bwhat do you think\b", r"\bany questions\b",
         r"\bstay tuned\b", r"\bdon't miss out\b", r"\bregardez ça\b", r"\bdites[- ]moi tout\b"]

URL = re.compile(r"https?://\S+|www\.\S+")
EXCLAIM_URGENT = re.compile(r"\b(now|today|last chance|hurry|only \d+ left|right now|maintenant|dernière chance)\b", re.I)


def split_posts(text):
    parts = re.split(r"^\s*---+\s*$", text, flags=re.M)
    return [p.strip() for p in parts if p.strip()]


def sentences(text):
    out = []
    for line in text.splitlines():
        line = line.strip()
        if not line:
            continue
        out.extend(s.strip() for s in re.split(r"(?<=[.!?…])\s+", line) if s.strip())
    return out


def analyse(post, max_ctas=1):
    sents = sentences(post)
    total_words = max(1, len(post.split()))
    found = []
    pos = 0
    for s in sents:
        w = len(s.split())
        low = s.lower()
        kinds = [k for k, pats in KINDS.items() if any(re.search(p, low) for p in pats)]
        has_url = bool(URL.search(s))
        # a closing question invites a reply even without a keyword
        if s.endswith("?") and not kinds and (s is sents[-1] or s is sents[-2 if len(sents) > 1 else -1]):
            kinds = ["comment"]
        if kinds or has_url:
            found.append({
                "sentence": s[:160],
                "kinds": kinds or ["link"],
                "position_pct": round(100 * pos / total_words),
                "vague": any(re.search(p, low) for p in VAGUE),
                "urgent": bool(EXCLAIM_URGENT.search(s)) and bool(kinds),
            })
        pos += w
    kinds_set = sorted({k for f in found for k in f["kinds"] if k != "link"})
    issues = []
    if not found:
        issues.append("NO_CTA: the post never tells the reader what to do next.")
    else:
        if len(kinds_set) > max_ctas:
            issues.append("COMPETING_ASKS: %d different asks (%s). Pick one main action." % (len(kinds_set), ", ".join(kinds_set)))
        if all(f["position_pct"] < 40 for f in found) and total_words > 60:
            issues.append("TOO_EARLY: every CTA sits in the first 40%% of the text, before the value is delivered.")
        if any(f["vague"] for f in found) and not [f for f in found if not f["vague"]]:
            issues.append("VAGUE: the only asks are generic. Say exactly what to do and what the reader gets.")
        if any(f["urgent"] for f in found):
            issues.append("URGENCY: pressure wording found. Keep it only if the deadline is real.")
        if all(f["kinds"] == ["link"] for f in found):
            issues.append("BARE_LINK: a link with no verb. Add a sentence saying why to click.")
        last_pos = max(f["position_pct"] for f in found)
        if last_pos < 60 and total_words > 60 and "TOO_EARLY" not in " ".join(issues):
            issues.append("NOT_AT_END: no CTA in the last 40%: readers who finish see no next step.")
        if len(found) > 3:
            issues.append("REPETITIVE: %d CTA sentences. Keep the strongest one or two." % len(found))
    return {"words": total_words, "ctas": found, "ask_types": kinds_set, "issues": issues}


def render(i, r):
    lines = ["Post %d: %d words, %d CTA sentence(s), ask types: %s" % (i, r["words"], len(r["ctas"]), ", ".join(r["ask_types"]) or "none")]
    for f in r["ctas"]:
        flag = " [vague]" if f["vague"] else ""
        lines.append("  at %d%% (%s)%s: %s" % (f["position_pct"], "/".join(f["kinds"]), flag, f["sentence"]))
    if r["issues"]:
        lines.extend("  ! " + x for x in r["issues"])
    else:
        lines.append("  OK: one clear ask, no problems found.")
    return "\n".join(lines)


def selftest():
    good = "I spent a month testing three ways to plan my week and the winner surprised me. " * 5 + "Reply with your favourite planning method."
    r = analyse(good)
    assert r["ask_types"] == ["comment"] and not r["issues"], r
    none = "Today I wanted to share what I learned about lighting for videos. " * 4
    r = analyse(none)
    assert r["issues"] and r["issues"][0].startswith("NO_CTA"), r
    multi = "Follow me for more. Buy my course today! Download the free guide. Book a call."
    r = analyse(multi)
    assert any(x.startswith("COMPETING_ASKS") for x in r["issues"]), r
    fr = analyse("Voici mon conseil du jour. Abonnez-vous à la chaîne.")
    assert fr["ask_types"] == ["follow"], fr
    link = analyse("New episode is out. https://example.com/ep1")
    assert any(x.startswith("BARE_LINK") for x in link["issues"]), link
    q = analyse("A short story about my week. " * 8 + "Which tool do you use?")
    assert q["ask_types"] == ["comment"], q
    vague = analyse("Long text here about nothing much. " * 10 + "Let me know.")
    assert any(x.startswith("VAGUE") for x in vague["issues"]), vague
    assert len(split_posts("a\n---\nb\n---\n\n")) == 2
    print("selftest OK")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("path", nargs="?", help="text file, or - for stdin")
    ap.add_argument("--max-asks", type=int, default=1, help="number of different ask types tolerated (default 1)")
    ap.add_argument("--json", action="store_true")
    ap.add_argument("--selftest", action="store_true")
    a = ap.parse_args()
    if a.selftest:
        selftest()
        return
    if not a.path:
        ap.error("give a file path or - for stdin")
    text = sys.stdin.read() if a.path == "-" else open(a.path, encoding="utf-8").read()
    posts = split_posts(text)
    if not posts:
        print("No text found.", file=sys.stderr)
        sys.exit(1)
    results = [analyse(p, a.max_asks) for p in posts]
    if a.json:
        print(json.dumps(results, indent=2, ensure_ascii=False))
    else:
        print("\n".join(render(i + 1, r) for i, r in enumerate(results)))


if __name__ == "__main__":
    main()
