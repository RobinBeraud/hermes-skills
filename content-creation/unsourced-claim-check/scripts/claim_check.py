#!/usr/bin/env python3
"""Flag sentences in a draft that make claims a reader may want a source for.

Usage:
  claim_check.py draft.txt          # human-readable report
  claim_check.py draft.txt --json   # JSON report
  cat draft.txt | claim_check.py -  # read from stdin
  claim_check.py --selftest
Standard library only. It flags sentences to review; it cannot judge truth.
"""
import argparse, json, re, sys

SOURCE_HINTS = re.compile(
    r"(https?://|www\.|according to|source:|study by|survey by|report by|\(\d{4}\)|"
    r"\[\d+\]|per the |data from|as reported by)", re.I)

RULES = [
    ("statistic", re.compile(r"\b\d+(?:[.,]\d+)?\s?(?:%|percent|per cent)|\b\d+\s?(?:out of|in)\s\d+\b|"
                             r"\b\d+(?:[.,]\d+)?\s?(?:x|times)\s(?:more|less|faster|higher|lower|better)", re.I),
     "Number presented as a fact. Add where it comes from, or say it is your own experience."),
    ("study-claim", re.compile(r"\b(studies show|research shows|research proves|science says|experts agree|"
                               r"experts say|scientists|studies have shown|data shows|surveys show)\b", re.I),
     "Vague authority. Name the study or drop the phrase."),
    ("absolute", re.compile(r"\b(always|never|everyone|nobody|no one|guaranteed|100%|proven|"
                            r"every single|impossible|without fail)\b", re.I),
     "Absolute wording. Soften it (often, usually, in my case) unless it is literally true."),
    ("superlative", re.compile(r"\b(best|#1|number one|fastest|cheapest|most effective|only way|"
                               r"ultimate|revolutionary|game[- ]changing|world[- ]class)\b", re.I),
     "Superlative. Say what you compared it with, or reword."),
    ("result-promise", re.compile(r"\b(you will (?:earn|make|gain|lose|grow|get)|you'll (?:earn|make|gain|lose|grow|get)|"
                                  r"get rich|double your|triple your|\d+k followers|overnight|risk[- ]free)\b", re.I),
     "Promise of results. Results vary; state what is typical or what you did yourself."),
    ("health-money", re.compile(r"\b(cure|cures|treats|detox|lose weight|burn fat|passive income|"
                                r"financial freedom|guaranteed returns|miracle)\b", re.I),
     "Health or money claim. These are sensitive in many places: check local advertising rules."),
]

def split_sentences(text):
    parts = re.split(r"(?<=[.!?])\s+|\n+", text)
    return [p.strip() for p in parts if p.strip()]

def analyze(text):
    findings = []
    for i, s in enumerate(split_sentences(text), 1):
        has_source = bool(SOURCE_HINTS.search(s))
        for kind, rx, advice in RULES:
            m = rx.search(s)
            if not m:
                continue
            if kind in ("statistic", "study-claim") and has_source:
                continue
            findings.append({"sentence_no": i, "type": kind, "match": m.group(0),
                             "sentence": s, "advice": advice})
    return findings

def render(findings, total):
    if not findings:
        return "No claims to review found. (This does not prove the text is accurate.)"
    out = [f"{len(findings)} item(s) to review in {total} sentences:\n"]
    for f in findings:
        out.append(f"[{f['type']}] sentence {f['sentence_no']}: \"{f['match']}\"")
        out.append(f"  > {f['sentence']}")
        out.append(f"  Why: {f['advice']}\n")
    return "\n".join(out)

def selftest():
    sample = ("Studies show that 80% of viewers leave in 3 seconds. "
              "According to Example Survey (2024), 40% of creators post weekly. "
              "This is the best tool and it always works. "
              "You will double your income overnight. "
              "I tried it for a month and liked it.")
    f = analyze(sample)
    types = [(x["sentence_no"], x["type"]) for x in f]
    assert (1, "statistic") in types and (1, "study-claim") in types, types
    assert not any(x["sentence_no"] == 2 for x in f), "sourced stat must not be flagged"
    assert (3, "superlative") in types and (3, "absolute") in types, types
    assert (4, "result-promise") in types, types
    assert not any(x["sentence_no"] == 5 for x in f), "personal sentence must pass"
    print("selftest OK")

def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("file", nargs="?", help="text file, or - for stdin")
    ap.add_argument("--json", action="store_true")
    ap.add_argument("--selftest", action="store_true")
    a = ap.parse_args()
    if a.selftest:
        return selftest()
    if not a.file:
        ap.error("give a file or --selftest")
    text = sys.stdin.read() if a.file == "-" else open(a.file, encoding="utf-8").read()
    f = analyze(text)
    if a.json:
        print(json.dumps(f, indent=2, ensure_ascii=False))
    else:
        print(render(f, len(split_sentences(text))))

if __name__ == "__main__":
    main()
