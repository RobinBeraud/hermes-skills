#!/usr/bin/env python3
"""Talk-time balance for interview, podcast and webinar transcripts.

Reads a transcript where each speaker is labelled and reports who talks how much.
Supported: "Name: text" lines (optional leading [00:01:02] or (00:01:02) timestamps)
and WebVTT files that use <v Name> voice tags. Python 3 standard library only.

  python3 talk_time.py transcript.txt
  python3 talk_time.py transcript.txt --host Alice --max-host-share 40
  python3 talk_time.py transcript.txt --json
  python3 talk_time.py --selftest
"""
import argparse, json, re, sys

TS = r"(?:\[|\()?\d{1,2}:\d{2}(?::\d{2})?(?:[.,]\d+)?(?:\]|\))?"
LABEL = re.compile(r"^\s*(?:" + TS + r"\s*)?([A-Za-z][\w.'\- ]{0,29}?)\s*(?:" + TS + r"\s*)?:\s+(\S.*)$")
LABEL_EMPTY = re.compile(r"^\s*(?:" + TS + r"\s*)?([A-Za-z][\w.'\- ]{0,29}?)\s*:\s*$")
VTT_VOICE = re.compile(r"<v(?:\.[\w.]+)?\s+([^>]+)>(.*?)(?:</v>|$)")
VTT_CUE = re.compile(r"^\s*(?:\d+\s*)?$|-->|^WEBVTT|^NOTE\b|^STYLE\b")
TAGS = re.compile(r"<[^>]+>")
WORD = re.compile(r"[\w'\u2019\-]+", re.UNICODE)


def words(t):
    return len(WORD.findall(t))


def parse(text, min_turns=2):
    """Return (turns, speakers). Turns = list of (speaker, text), consecutive lines of one speaker merged."""
    lines = text.splitlines()
    raw = []  # (speaker or None, text)
    if any("<v" in l and "-->" not in l for l in lines):
        for l in lines:
            if VTT_CUE.search(l):
                continue
            m = VTT_VOICE.search(l)
            if m:
                raw.append((m.group(1).strip(), TAGS.sub("", m.group(2)).strip()))
            elif l.strip():
                raw.append((None, TAGS.sub("", l).strip()))
    else:
        for l in lines:
            if not l.strip():
                continue
            m = LABEL.match(l)
            if m:
                raw.append((m.group(1).strip(), m.group(2).strip()))
                continue
            m = LABEL_EMPTY.match(l)
            if m:
                raw.append((m.group(1).strip(), ""))
            else:
                raw.append((None, l.strip()))
    counts = {}
    for s, _ in raw:
        if s:
            counts[s] = counts.get(s, 0) + 1
    valid = {s for s, c in counts.items() if c >= min_turns}
    turns = []
    for s, t in raw:
        if s and s not in valid:  # label seen only once: probably a normal sentence such as "Note: ..."
            s, t = None, (s + ": " + t).strip()
        if s is None:
            if turns:
                turns[-1][1] += " " + t
            continue
        if turns and turns[-1][0] == s:
            turns[-1][1] += " " + t
        else:
            turns.append([s, t])
    return [(s, t) for s, t in turns], sorted(valid)


def analyse(turns, interject=3):
    st = {}
    for i, (s, t) in enumerate(turns):
        w = words(t)
        d = st.setdefault(s, {"words": 0, "turns": 0, "questions": 0, "interjections": 0,
                              "longest_turn_words": 0, "longest_turn_index": None})
        d["words"] += w
        d["turns"] += 1
        d["questions"] += t.count("?")
        if w <= interject:
            d["interjections"] += 1
        if w > d["longest_turn_words"]:
            d["longest_turn_words"], d["longest_turn_index"] = w, i + 1
    total = sum(d["words"] for d in st.values())
    for d in st.values():
        d["share_percent"] = round(100.0 * d["words"] / total, 1) if total else 0.0
        d["avg_words_per_turn"] = round(d["words"] / d["turns"], 1)
    return {"total_words": total, "total_turns": len(turns), "speakers": st}


def verdicts(res, host=None, max_host=None, min_guest=None):
    out = []
    sp = res["speakers"]
    if len(sp) < 2:
        out.append("Only one speaker found: nothing to balance. Check the labels (\"Name: text\").")
        return out
    top = max(sp, key=lambda k: sp[k]["words"])
    if host and host not in sp:
        out.append("Host name %r not found. Speakers: %s." % (host, ", ".join(sorted(sp))))
        host = None
    if host:
        h = sp[host]["share_percent"]
        if max_host is not None and h > max_host:
            out.append("%s speaks %.1f%% of the words, above your limit of %.0f%%. Consider shorter questions and fewer comments." % (host, h, max_host))
        elif max_host is not None:
            out.append("%s speaks %.1f%% of the words, within your limit of %.0f%%." % (host, h, max_host))
        if min_guest is not None:
            others = round(100.0 - h, 1)
            if others < min_guest:
                out.append("Guests together get %.1f%%, below your target of %.0f%%." % (others, min_guest))
            else:
                out.append("Guests together get %.1f%%, meeting your target of %.0f%%." % (others, min_guest))
    elif sp[top]["share_percent"] >= 70:
        out.append("%s speaks %.1f%% of the words: this reads like a monologue, not a conversation." % (top, sp[top]["share_percent"]))
    for s, d in sp.items():
        if d["longest_turn_words"] >= 250:
            out.append("%s has a very long uninterrupted turn (%d words, turn #%d). Fine for a story, tiring for a listener if it repeats." % (s, d["longest_turn_words"], d["longest_turn_index"]))
    if res["total_turns"] >= 6 and all(d["interjections"] == 0 for d in sp.values()):
        out.append("No short reactions (3 words or fewer) at all: the exchange may feel scripted, or reactions were cut from the transcript.")
    return out


def render(res, notes):
    L = ["Total: %d words, %d turns, %d speakers" % (res["total_words"], res["total_turns"], len(res["speakers"])), ""]
    L.append("%-18s %7s %7s %6s %9s %9s %8s" % ("Speaker", "Words", "Share", "Turns", "Avg/turn", "Questions", "Longest"))
    for s, d in sorted(res["speakers"].items(), key=lambda kv: -kv[1]["words"]):
        L.append("%-18s %7d %6.1f%% %6d %9.1f %9d %8d" % (s[:18], d["words"], d["share_percent"], d["turns"], d["avg_words_per_turn"], d["questions"], d["longest_turn_words"]))
    L.append("")
    L.append("Notes:")
    L += ["- " + n for n in notes] or ["- Nothing unusual."]
    L.append("(Share is by word count, not by time. Words are only a proxy: fast and slow speakers differ.)")
    return "\n".join(L)


SAMPLE = """Alice: Welcome to the show. Today we talk about starting a newsletter. Where did you begin?
Bob: I began with a notebook and one reader, my sister. Then I wrote every Sunday for a year and slowly people forwarded it to friends. The key thing was keeping the same day every week, even when I had little to say.
Alice: Right.
Bob: Yes. And I learned to write shorter. Early issues were long because I was afraid of missing something.
Alice: What would you tell a beginner?
Bob: Pick a day, pick one idea per issue, and send it.
Note: this is a made-up sample.
Alice: Thanks, that is clear.
"""


def selftest():
    turns, speakers = parse(SAMPLE)
    assert speakers == ["Alice", "Bob"], speakers
    assert len(turns) == 7, len(turns)  # the "Note:" line is merged into the previous turn
    assert "made-up sample" in turns[5][1]
    res = analyse(turns)
    a, b = res["speakers"]["Alice"], res["speakers"]["Bob"]
    assert a["turns"] == 4 and b["turns"] == 3, (a, b)
    assert a["questions"] == 2 and a["interjections"] == 1, a
    assert abs(a["share_percent"] + b["share_percent"] - 100) < 0.2
    assert b["words"] > a["words"]
    assert any("limit" in v for v in verdicts(res, host="Alice", max_host=10))
    # consecutive lines of one speaker merge into one turn
    t2, _ = parse("A: one two\nA: three\nB: four\nA: five\nB: six\n")
    assert [(s, words(t)) for s, t in t2] == [("A", 3), ("B", 1), ("A", 1), ("B", 1)], t2
    # timestamps
    t3, sp3 = parse("[00:00:01] Ann: Hello there\n[00:00:05] Ben: Hi\n(00:00:09) Ann: Ready?\n[00:00:11] Ben: Yes\n")
    assert sp3 == ["Ann", "Ben"] and len(t3) == 4, (t3, sp3)
    # WebVTT
    vtt = ("WEBVTT\n\n1\n00:00:00.000 --> 00:00:02.000\n<v Ann>Hello there everyone\n\n"
           "2\n00:00:02.000 --> 00:00:04.000\n<v Ben>Hi Ann</v>\n\n"
           "3\n00:00:04.000 --> 00:00:06.000\n<v Ann>Shall we start?\n")
    t4, sp4 = parse(vtt, min_turns=1)
    assert sp4 == ["Ann", "Ben"] and len(t4) == 3 and words(t4[0][1]) == 3, t4
    print("selftest OK")


def main():
    p = argparse.ArgumentParser(description="Who talks how much in a labelled transcript.")
    p.add_argument("file", nargs="?")
    p.add_argument("--host", help="speaker name of the host/interviewer")
    p.add_argument("--max-host-share", type=float, help="warn if the host exceeds this percent of words")
    p.add_argument("--min-guest-share", type=float, help="warn if all other speakers together are below this percent")
    p.add_argument("--min-turns", type=int, default=2, help="a label must appear this many times to count as a speaker (default 2)")
    p.add_argument("--json", action="store_true")
    p.add_argument("--selftest", action="store_true")
    a = p.parse_args()
    if a.selftest:
        return selftest()
    if not a.file:
        p.error("give a transcript file or --selftest")
    text = open(a.file, encoding="utf-8", errors="replace").read()
    turns, speakers = parse(text, a.min_turns)
    if not turns:
        sys.exit("No labelled speakers found. Expected lines like \"Name: text\" or WebVTT <v Name> tags.")
    res = analyse(turns)
    notes = verdicts(res, a.host, a.max_host_share, a.min_guest_share)
    if a.json:
        res["notes"] = notes
        print(json.dumps(res, indent=2, ensure_ascii=False))
    else:
        print(render(res, notes))


if __name__ == "__main__":
    main()
