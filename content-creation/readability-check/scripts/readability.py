#!/usr/bin/env python3
"""Readability check for creator copy (captions, posts, newsletters, scripts).

Standard library only. Usage:
  readability.py FILE [--lang en|fr] [--max-sentence 25] [--json]
  cat draft.txt | readability.py - --lang en
  readability.py --selftest
Scores are heuristics (syllables are estimated), good for comparing drafts.
"""
import argparse, json, re, sys

URL = re.compile(r"https?://\S+|www\.\S+")
ABBR = {"mr", "mrs", "ms", "dr", "prof", "vs", "etc", "e.g", "i.e", "st", "m", "mme"}


def clean(text):
    text = URL.sub("", text)
    text = re.sub(r"\[([^\]]*)\]\([^)]*\)", r"\1", text)      # markdown links -> label
    text = re.sub(r"(?m)^\s*#{1,6}\s+.*$", "", text)           # markdown headings
    text = re.sub(r"[#@]\w+", "", text)                        # hashtags, mentions
    text = re.sub(r"[*_`>]", "", text)
    return text


def words_of(s):
    return re.findall(r"[A-Za-zÀ-ÖØ-öø-ÿ]+(?:['’-][A-Za-zÀ-ÖØ-öø-ÿ]+)*", s)


def split_sentences(par):
    par = re.sub(r"\s+", " ", par).strip()
    out, start = [], 0
    for m in re.finditer(r"[.!?…]+[\"')\]]*\s+", par):
        before = par[start:m.start()].split(" ")[-1].lower().rstrip(".")
        if before in ABBR:
            continue
        out.append(par[start:m.end()].strip())
        start = m.end()
    tail = par[start:].strip()
    if tail:
        out.append(tail)
    return [s for s in out if words_of(s)]


def syllables(word, lang):
    w = word.lower()
    w = re.sub(r"[^a-zà-ÿ]", "", w)
    if not w:
        return 0
    vowels = "aeiouyàâäéèêëîïôöùûüœæ"
    groups = len(re.findall("[%s]+" % vowels, w))
    if lang == "en":
        if w.endswith("e") and not w.endswith(("le", "ee")) and groups > 1:
            groups -= 1
        elif w.endswith(("es", "ed")) and groups > 1 and not w.endswith(("ted", "ded", "ses", "zes", "ces", "ges")):
            groups -= 1
    else:
        if w.endswith("e") and groups > 1:        # mute final e
            groups -= 1
        elif w.endswith(("es", "ent")) and groups > 1 and len(w) > 4:
            groups -= 1
    return max(groups, 1)


def label(score):
    for limit, text in ((90, "very easy"), (80, "easy"), (70, "fairly easy"), (60, "plain, standard"),
                        (50, "fairly hard"), (30, "hard"), (-10**9, "very hard")):
        if score >= limit:
            return text


def analyze(text, lang="en", max_sentence=25):
    text = clean(text)
    pars = [p for p in re.split(r"\n\s*\n", text) if words_of(p)]
    sentences, par_info = [], []
    for i, p in enumerate(pars, 1):
        ss = split_sentences(p)
        par_info.append({"paragraph": i, "sentences": len(ss), "words": len(words_of(p))})
        sentences += ss
    allw = [w for s in sentences for w in words_of(s)]
    if not allw or not sentences:
        return {"error": "no text to analyse"}
    syl = [syllables(w, lang) for w in allw]
    asl = len(allw) / len(sentences)
    asw = sum(syl) / len(allw)
    if lang == "en":
        score = 206.835 - 1.015 * asl - 84.6 * asw
        grade = 0.39 * asl + 11.8 * asw - 15.59
    else:
        score = 207 - 1.015 * asl - 73.6 * asw      # Kandel-Moles French adaptation
        grade = None
    long_s = sorted(({"words": len(words_of(s)), "text": s} for s in sentences
                     if len(words_of(s)) > max_sentence), key=lambda d: -d["words"])
    heavy = {}
    for w, n in zip(allw, syl):
        if n >= 4 and len(w) > 8:
            heavy[w.lower()] = heavy.get(w.lower(), 0) + 1
    wall = [p for p in par_info if p["sentences"] > 4 or p["words"] > 80]
    return {
        "language": lang,
        "words": len(allw), "sentences": len(sentences), "paragraphs": len(pars),
        "avg_words_per_sentence": round(asl, 1),
        "avg_syllables_per_word": round(asw, 2),
        "reading_ease": round(score, 1), "reading_ease_label": label(score),
        "grade_level": None if grade is None else round(grade, 1),
        "long_sentences": long_s,
        "long_words": sorted(heavy, key=lambda k: -heavy[k])[:15],
        "dense_paragraphs": wall,
    }


def render(r):
    if "error" in r:
        return "Error: " + r["error"]
    g = "" if r["grade_level"] is None else " | US grade ~%s" % r["grade_level"]
    lines = ["Words: %d | Sentences: %d | Paragraphs: %d" % (r["words"], r["sentences"], r["paragraphs"]),
             "Avg sentence: %s words | Avg syllables/word: %s" % (r["avg_words_per_sentence"], r["avg_syllables_per_word"]),
             "Reading ease: %s (%s)%s" % (r["reading_ease"], r["reading_ease_label"], g)]
    if r["long_sentences"]:
        lines.append("Long sentences:")
        lines += ["  - (%d words) %s" % (d["words"], d["text"][:140]) for d in r["long_sentences"]]
    if r["long_words"]:
        lines.append("Long words to consider swapping: " + ", ".join(r["long_words"]))
    if r["dense_paragraphs"]:
        lines.append("Dense paragraphs (split them): " + ", ".join(
            "#%d (%d sentences, %d words)" % (p["paragraph"], p["sentences"], p["words"]) for p in r["dense_paragraphs"]))
    return "\n".join(lines)


def selftest():
    easy = "I wrote a post. It was short. People liked it.\n\nThe next one was fun too."
    hard = ("Notwithstanding considerable organisational complexity, the implementation of comprehensive "
            "interdepartmental communication methodologies necessitates extraordinarily sophisticated "
            "coordination mechanisms throughout the entire administrative infrastructure of the organisation.")
    a, b = analyze(easy), analyze(hard, max_sentence=20)
    assert a["sentences"] == 4 and a["paragraphs"] == 2, a
    assert a["reading_ease"] > 80, a
    assert b["reading_ease"] < 10, b
    assert len(b["long_sentences"]) == 1 and b["long_words"], b
    assert syllables("make", "en") == 1 and syllables("little", "en") == 2 and syllables("beautiful", "en") == 3
    fr = analyze("Je publie une vidéo. Elle est courte. Tout le monde l'aime.", "fr")
    assert fr["sentences"] == 3 and fr["reading_ease"] > 80, fr
    assert analyze("https://example.com #tag")["error"]
    assert analyze("Dr. Smith spoke. Then he left.")["sentences"] == 2
    print("selftest OK")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("file", nargs="?", help="text file, or - for stdin")
    ap.add_argument("--lang", choices=["en", "fr"], default="en")
    ap.add_argument("--max-sentence", type=int, default=25)
    ap.add_argument("--json", action="store_true")
    ap.add_argument("--selftest", action="store_true")
    a = ap.parse_args()
    if a.selftest:
        return selftest()
    if not a.file:
        ap.error("give a file or - for stdin")
    text = sys.stdin.read() if a.file == "-" else open(a.file, encoding="utf-8").read()
    r = analyze(text, a.lang, a.max_sentence)
    print(json.dumps(r, ensure_ascii=False, indent=2) if a.json else render(r))
    return 1 if "error" in r else 0


if __name__ == "__main__":
    sys.exit(main())
