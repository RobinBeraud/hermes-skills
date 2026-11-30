#!/usr/bin/env python3
"""Estimate spoken duration of a video/podcast script and flag hard-to-say lines.

Usage:
  script_timing.py script.txt [--wpm 150] [--target 60] [--max-sentence 25] [--json]
  script_timing.py --selftest

Script format: plain text. Lines starting with '#' or '[' are treated as section
markers/stage directions and are NOT counted as spoken words (a section marker
starts a new section for the per-section timing). Blank lines are ignored.
"""
import argparse, json, re, sys

def words(text):
    return re.findall(r"[A-Za-z0-9\u00C0-\u024F]+(?:['\u2019\-][A-Za-z0-9\u00C0-\u024F]+)*", text)

def sentences(text):
    parts = re.split(r"(?<=[.!?\u2026])\s+", text.strip())
    return [p for p in parts if p]

def parse(text):
    sections, cur = [], {"name": "Intro", "lines": []}
    for raw in text.splitlines():
        line = raw.strip()
        if not line:
            continue
        if line.startswith("#") or (line.startswith("[") and line.endswith("]")):
            name = line.strip("#[] ").strip() or "Section"
            if cur["lines"]:
                sections.append(cur)
                cur = {"name": name, "lines": []}
            else:
                cur["name"] = name
            continue
        cur["lines"].append(line)
    if cur["lines"]:
        sections.append(cur)
    return sections

def analyze(text, wpm=150, target=None, max_sentence=25):
    secs = parse(text)
    out, total_words, flags = [], 0, []
    for s in secs:
        body = " ".join(s["lines"])
        n = len(words(body))
        pauses = len(re.findall(r"[.!?\u2026]", body)) * 0.3 + len(re.findall(r"[,;:]", body)) * 0.1
        secs_est = n / wpm * 60 + pauses
        out.append({"section": s["name"], "words": n, "seconds": round(secs_est, 1)})
        total_words += n
        for sent in sentences(body):
            wc = len(words(sent))
            if wc > max_sentence:
                flags.append({"section": s["name"], "words": wc, "sentence": sent[:90] + ("..." if len(sent) > 90 else "")})
    total = round(sum(o["seconds"] for o in out), 1)
    res = {"wpm": wpm, "total_words": total_words, "total_seconds": total, "sections": out, "long_sentences": flags}
    if target:
        diff = round(total - target, 1)
        res["target_seconds"] = target
        res["difference_seconds"] = diff
        res["verdict"] = "on target" if abs(diff) <= target * 0.1 else ("too long" if diff > 0 else "too short")
        if diff > 0:
            res["words_to_cut"] = int(diff / 60 * wpm)
    return res

def fmt(sec):
    return f"{int(sec // 60)}:{int(sec % 60):02d}"

def report(r):
    L = [f"Pace: {r['wpm']} words/min | Words: {r['total_words']} | Estimated: {fmt(r['total_seconds'])}"]
    for s in r["sections"]:
        L.append(f"  - {s['section']}: {s['words']} words, {fmt(s['seconds'])}")
    if "target_seconds" in r:
        L.append(f"Target {fmt(r['target_seconds'])}: {r['verdict']} ({r['difference_seconds']:+}s)")
        if "words_to_cut" in r:
            L.append(f"  Cut roughly {r['words_to_cut']} words to fit.")
    if r["long_sentences"]:
        L.append("Hard to say in one breath:")
        for f in r["long_sentences"]:
            L.append(f"  - [{f['section']}] {f['words']} words: {f['sentence']}")
    return "\n".join(L)

def selftest():
    sample = "# Hook\nStop scrolling. This takes ten seconds.\n[Body]\n" + " ".join(["word"] * 150) + ".\n"
    r = analyze(sample, wpm=150, target=30, max_sentence=25)
    assert [s["section"] for s in r["sections"]] == ["Hook", "Body"], r
    assert r["sections"][0]["words"] == 6, r
    assert r["sections"][1]["words"] == 150, r
    assert r["verdict"] == "too long" and r["words_to_cut"] > 0, r
    assert len(r["long_sentences"]) == 1, r
    assert words("don't stop-motion") == ["don't", "stop-motion"]
    print("selftest OK")
    print(report(r))

def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("file", nargs="?")
    ap.add_argument("--wpm", type=int, default=150)
    ap.add_argument("--target", type=float, help="target length in seconds")
    ap.add_argument("--max-sentence", type=int, default=25)
    ap.add_argument("--json", action="store_true")
    ap.add_argument("--selftest", action="store_true")
    a = ap.parse_args()
    if a.selftest:
        return selftest()
    if not a.file:
        ap.error("file required")
    text = sys.stdin.read() if a.file == "-" else open(a.file, encoding="utf-8").read()
    r = analyze(text, a.wpm, a.target, a.max_sentence)
    print(json.dumps(r, indent=2) if a.json else report(r))

if __name__ == "__main__":
    main()
