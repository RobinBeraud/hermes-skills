#!/usr/bin/env python3
"""Count filler words and repeated phrases in a transcript (.txt, .srt, .vtt).

Usage:
  python3 filler_check.py transcript.srt
  python3 filler_check.py transcript.txt --words 150      # no timestamps: give speaking pace
  python3 filler_check.py transcript.vtt --extra "right,so yeah" --json
  python3 filler_check.py --selftest
Standard library only.
"""
import argparse, json, re, sys
from collections import Counter

DEFAULT_FILLERS = ["um", "uh", "er", "ah", "hmm", "like", "you know", "i mean",
                   "kind of", "sort of", "basically", "actually", "literally",
                   "honestly", "right", "so yeah", "anyway", "okay so"]
# Words that are fillers only sometimes: reported but flagged as "check context".
AMBIGUOUS = {"like", "right", "actually", "literally", "honestly", "anyway"}
STOP = set("the a an and or but of to in on at is are was were be it this that i you we they he she for with as so".split())

TS = re.compile(r"(\d{1,2}):(\d{2}):(\d{2})[.,](\d{1,3})\s*-->\s*(\d{1,2}):(\d{2}):(\d{2})[.,](\d{1,3})")


def secs(h, m, s, ms):
    return int(h) * 3600 + int(m) * 60 + int(s) + int(ms.ljust(3, "0")) / 1000


def parse(text):
    """Return (cues, duration). cues = list of (start_or_None, text)."""
    cues, start, end_max, buf = [], None, 0.0, []
    has_ts = False

    def flush():
        nonlocal buf, start
        if buf:
            cues.append((start, " ".join(buf)))
        buf, start = [], None

    for line in text.splitlines():
        line = line.strip()
        m = TS.search(line)
        if m:
            flush()
            has_ts = True
            g = m.groups()
            start = secs(*g[:4])
            end_max = max(end_max, secs(*g[4:]))
            continue
        if not line or line.isdigit() or line.upper().startswith(("WEBVTT", "NOTE", "KIND:", "LANGUAGE:")):
            if not line:
                flush() if has_ts else None
            continue
        line = re.sub(r"<[^>]+>", "", line)
        if has_ts:
            buf.append(line)
        else:
            cues.append((None, line))
    flush()
    return cues, (end_max if has_ts else None)


def words_of(s):
    return re.findall(r"[a-z']+", s.lower())


def count_phrase(tokens, phrase):
    p = phrase.lower().split()
    n = len(p)
    return sum(1 for i in range(len(tokens) - n + 1) if tokens[i:i + n] == p)


def analyse(text, fillers, words_per_min=None):
    cues, duration = parse(text)
    all_tokens = words_of(" ".join(c[1] for c in cues))
    total = len(all_tokens)
    counts = {f: count_phrase(all_tokens, f) for f in fillers}
    counts = {k: v for k, v in counts.items() if v}
    filler_total = sum(counts.values())
    minutes = None
    if duration:
        minutes = duration / 60
    elif words_per_min:
        minutes = total / words_per_min
    # repeated 3-word phrases (skip ones made only of stop words)
    tri = Counter(" ".join(all_tokens[i:i + 3]) for i in range(max(0, total - 2)))
    repeats = [(p, c) for p, c in tri.most_common(50)
               if c >= 3 and not all(w in STOP for w in p.split())][:5]
    # cues with the densest fillers
    dense = []
    for start, t in cues:
        tk = words_of(t)
        n = sum(count_phrase(tk, f) for f in fillers)
        if n >= 2:
            dense.append((n, start, t))
    dense.sort(key=lambda x: -x[0])
    return {
        "total_words": total,
        "filler_total": filler_total,
        "filler_percent_of_words": round(100 * filler_total / total, 1) if total else 0.0,
        "minutes": round(minutes, 1) if minutes else None,
        "fillers_per_minute": round(filler_total / minutes, 1) if minutes else None,
        "counts": dict(sorted(counts.items(), key=lambda x: -x[1])),
        "check_context": sorted(k for k in counts if k in AMBIGUOUS),
        "repeated_phrases": repeats,
        "densest_lines": [{"fillers": n, "at": fmt(s), "text": t[:140]} for n, s, t in dense[:5]],
    }


def fmt(s):
    if s is None:
        return None
    return "%02d:%02d" % (s // 60, s % 60)


def report(r):
    out = ["Words: %d | Filler hits: %d (%s%% of words)" % (r["total_words"], r["filler_total"], r["filler_percent_of_words"])]
    if r["fillers_per_minute"] is not None:
        out.append("About %s fillers per minute over %s min" % (r["fillers_per_minute"], r["minutes"]))
    out.append("Counts: " + (", ".join("%s x%d" % kv for kv in r["counts"].items()) or "none"))
    if r["check_context"]:
        out.append("Check context (not always fillers): " + ", ".join(r["check_context"]))
    if r["repeated_phrases"]:
        out.append("Repeated phrases: " + "; ".join('"%s" x%d' % p for p in r["repeated_phrases"]))
    for d in r["densest_lines"]:
        out.append("Dense line %s: %s" % (d["at"] or "-", d["text"]))
    return "\n".join(out)


SAMPLE = """1
00:00:00,000 --> 00:00:05,000
So um today we are going to talk about, you know, editing.

2
00:00:05,000 --> 00:00:12,000
Basically it is, like, uh, actually really simple and um basically fast.

3
00:00:12,000 --> 00:00:20,000
Cut the dead air. Cut the dead air. Cut the dead air, okay.
"""


def selftest():
    r = analyse(SAMPLE, DEFAULT_FILLERS)
    assert r["counts"].get("um") == 2, r
    assert r["counts"].get("basically") == 2, r
    assert r["counts"].get("you know") == 1, r
    assert r["minutes"] == 0.3, r
    assert r["repeated_phrases"] and r["repeated_phrases"][0][0].startswith("cut the dead"), r
    assert r["densest_lines"][0]["at"] == "00:05", r
    r2 = analyse("um hello um world", DEFAULT_FILLERS, words_per_min=2)
    assert r2["minutes"] == 2.0 and r2["fillers_per_minute"] == 1.0, r2
    print("selftest OK")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("file", nargs="?")
    ap.add_argument("--words", type=float, help="speaking pace in words/min, used when no timestamps")
    ap.add_argument("--extra", default="", help="comma-separated extra filler words/phrases")
    ap.add_argument("--only", default="", help="comma-separated list replacing the default fillers")
    ap.add_argument("--json", action="store_true")
    ap.add_argument("--selftest", action="store_true")
    a = ap.parse_args()
    if a.selftest:
        return selftest()
    if not a.file:
        ap.error("give a transcript file or --selftest")
    fillers = [x.strip().lower() for x in a.only.split(",") if x.strip()] or list(DEFAULT_FILLERS)
    fillers += [x.strip().lower() for x in a.extra.split(",") if x.strip()]
    with open(a.file, encoding="utf-8", errors="replace") as f:
        text = f.read()
    r = analyse(text, fillers, a.words)
    print(json.dumps(r, indent=2) if a.json else report(r))


if __name__ == "__main__":
    main()
