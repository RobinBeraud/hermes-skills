#!/usr/bin/env python3
"""Emoji usage audit for social posts (standard library only).

Input: a text file or CSV. Posts in a text file are separated by a line containing only '---'
(or by blank lines with --blank-split). For CSV use --csv and --column NAME.
"""
import argparse, csv, json, re, sys, unicodedata
from collections import Counter

ZWJ, VS16 = "\u200d", "\ufe0f"
RANGES = [(0x1F300, 0x1FAFF), (0x2600, 0x27BF), (0x2300, 0x23FF), (0x2B00, 0x2BFF),
          (0x1F000, 0x1F2FF), (0x2190, 0x21FF), (0x2900, 0x297F), (0x3030, 0x3030), (0x303D, 0x303D),
          (0x00A9, 0x00A9), (0x00AE, 0x00AE), (0x203C, 0x203C), (0x2049, 0x2049), (0x2122, 0x2122), (0x2139, 0x2139),
          (0x24C2, 0x24C2), (0x25AA, 0x25FE), (0x3297, 0x3299)]
FLAG = (0x1F1E6, 0x1F1FF)
SKIN = (0x1F3FB, 0x1F3FF)


def _is_pict(ch):
    cp = ord(ch)
    return any(a <= cp <= b for a, b in RANGES)


def find_emojis(text):
    """Return list of (start, end, string) for each emoji (ZWJ sequences and flags count as one)."""
    out, i, n = [], 0, len(text)
    while i < n:
        ch, cp = text[i], ord(text[i])
        start = i
        if FLAG[0] <= cp <= FLAG[1]:
            j = i + 1
            if j < n and FLAG[0] <= ord(text[j]) <= FLAG[1]:
                j += 1
            out.append((start, j, text[start:j])); i = j; continue
        if ch in "0123456789#*" and i + 1 < n and text[i + 1] in (VS16, "\u20e3"):
            j = i + 1
            while j < n and text[j] in (VS16, "\u20e3"):
                j += 1
            if "\u20e3" in text[i:j]:
                out.append((start, j, text[start:j])); i = j; continue
        if _is_pict(ch):
            # Plain symbols from the old ranges only count with the emoji marker, except the main emoji blocks
            j = i + 1
            while j < n and (text[j] == VS16 or SKIN[0] <= ord(text[j]) <= SKIN[1]):
                j += 1
            while j < n and text[j] == ZWJ and j + 1 < n and (_is_pict(text[j + 1]) or FLAG[0] <= ord(text[j+1]) <= FLAG[1]):
                j += 2
                while j < n and (text[j] == VS16 or SKIN[0] <= ord(text[j]) <= SKIN[1]):
                    j += 1
            s = text[start:j]
            if cp >= 0x1F000 or VS16 in s or ZWJ in s or 0x2600 <= cp <= 0x27BF and cp not in (0x2605, 0x2606, 0x2713, 0x2714, 0x2715, 0x2716, 0x2717, 0x2718, 0x2022):
                out.append((start, j, s))
            i = j; continue
        i += 1
    return out


def analyse(post, max_emojis=5, max_cluster=3):
    ems = find_emojis(post)
    words = len(re.findall(r"[^\W_]+", re.sub(r"[\U0001F000-\U0001FAFF\u2600-\u27BF]", " ", post)))
    flags = []
    count = len(ems)
    if count == 0 and words == 0:
        return {"emojis": 0, "words": 0, "flags": ["empty post"], "top": []}
    if count > max_emojis:
        flags.append(f"too many emojis: {count} (limit {max_emojis})")
    if words and count / words > 0.15 and count > 2:
        flags.append(f"high emoji-to-word ratio: {count} emojis for {words} words")
    if words == 0 and count:
        flags.append("emoji-only post: unreadable for screen-reader users and gives search nothing to index")
    # clusters: emojis directly next to each other (optionally separated by spaces)
    biggest, run = 0, 0
    prev_end = None
    for s, e, _ in ems:
        if prev_end is not None and not post[prev_end:s].strip():
            run += 1
        else:
            run = 1
        biggest = max(biggest, run); prev_end = e
    if biggest > max_cluster:
        flags.append(f"emoji cluster of {biggest} in a row (limit {max_cluster}): screen readers read every name aloud")
    # emoji used as bullets
    lines = [l for l in post.splitlines() if l.strip()]
    lead = sum(1 for l in lines if find_emojis(l.strip()[:8]) and find_emojis(l.strip()[:8])[0][0] == 0)
    if len(lines) >= 3 and lead / len(lines) >= 0.6:
        flags.append(f"{lead} of {len(lines)} lines start with an emoji (emoji bullets): check that the list still reads well without them")
    # repeated same emoji
    c = Counter(s for _, _, s in ems)
    for em, k in c.most_common(1):
        if k >= 4:
            flags.append(f"same emoji repeated {k} times: {em}")
    # sentence-ending / mid-word replacement hint
    if re.search(r"\w\s*[\U0001F300-\U0001FAFF]\s*\w", post) and count and words:
        pass
    return {"emojis": count, "words": words, "flags": flags, "top": [(k, v) for k, v in c.most_common(3)]}


def load_posts(path, csv_mode, column, blank_split):
    if csv_mode:
        with open(path, newline="", encoding="utf-8-sig") as f:
            rd = csv.DictReader(f)
            if column not in (rd.fieldnames or []):
                sys.exit(f"Column '{column}' not found. Available: {', '.join(rd.fieldnames or [])}")
            return [r[column] or "" for r in rd]
    text = open(path, encoding="utf-8").read()
    parts = re.split(r"\n\s*\n" if blank_split else r"(?m)^\s*---\s*$", text)
    return [p.strip() for p in parts if p.strip()]


def run(posts, max_emojis, max_cluster):
    res = [analyse(p, max_emojis, max_cluster) for p in posts]
    return res


def report(posts, res, as_json):
    total = Counter()
    for p in posts:
        total.update(s for _, _, s in find_emojis(p))
    n = len(posts)
    flagged = sum(1 for r in res if r["flags"])
    avg = sum(r["emojis"] for r in res) / n if n else 0
    if as_json:
        print(json.dumps({"posts": n, "flagged": flagged, "avg_emojis": round(avg, 2),
                          "top_emojis": total.most_common(5),
                          "details": [{"n": i + 1, "preview": posts[i][:50], **r} for i, r in enumerate(res)]}, ensure_ascii=False, indent=2))
        return
    print(f"Posts analysed: {n} | with at least one flag: {flagged} | average emojis per post: {avg:.1f}")
    if total:
        print("Most used: " + ", ".join(f"{e} x{k}" for e, k in total.most_common(5)))
    for i, r in enumerate(res):
        if r["flags"]:
            prev = posts[i][:50].replace("\n", " ")
            print(f"\n#{i+1} \"{prev}...\"  ({r['emojis']} emojis, {r['words']} words)")
            for f in r["flags"]:
                print(f"  - {f}")
    if not flagged:
        print("No flags raised.")


def selftest():
    assert len(find_emojis("Hello 🚀 world 😀")) == 2
    assert len(find_emojis("Family 👨‍👩‍👧 here")) == 1, find_emojis("Family 👨‍👩‍👧 here")
    assert len(find_emojis("Go 🇫🇷 and 🇺🇸")) == 2
    assert len(find_emojis("Wave 👋🏽 ok")) == 1
    assert len(find_emojis("Step 1️⃣ done")) == 1
    assert len(find_emojis("Plain text, 100% fine. (c) 2026 - a, b: c!")) == 0
    assert len(find_emojis("Check ✅ and ❤️")) == 2
    a = analyse("Big news 🔥🔥🔥🔥🔥🔥 out now")
    assert any("too many" in f for f in a["flags"]) and any("cluster" in f for f in a["flags"]), a
    a = analyse("🎉🎉")
    assert any("emoji-only" in f for f in a["flags"]), a
    a = analyse("✅ one\n✅ two\n✅ three\n✅ four")
    assert any("start with an emoji" in f for f in a["flags"]), a
    a = analyse("A calm post with one 🙂 only, about a normal day at the desk.")
    assert a["flags"] == [], a
    posts = ["Hi 😀\n---\nBye"]
    import tempfile, os
    with tempfile.TemporaryDirectory() as d:
        p = os.path.join(d, "p.txt"); open(p, "w", encoding="utf-8").write("Hi 😀\n---\nBye\n---\n🔥🔥🔥🔥 launch")
        ps = load_posts(p, False, None, False)
        assert len(ps) == 3, ps
        c = os.path.join(d, "p.csv"); open(c, "w", encoding="utf-8").write("id,caption\n1,Hello 😀\n2,Plain\n")
        assert load_posts(c, True, "caption", False) == ["Hello 😀", "Plain"]
    print("selftest OK")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("file", nargs="?")
    ap.add_argument("--csv", action="store_true", help="input is a CSV file")
    ap.add_argument("--column", default="caption", help="CSV column holding the post text (default: caption)")
    ap.add_argument("--blank-split", action="store_true", help="split text posts on blank lines instead of '---'")
    ap.add_argument("--max-emojis", type=int, default=5)
    ap.add_argument("--max-cluster", type=int, default=3)
    ap.add_argument("--json", action="store_true")
    ap.add_argument("--selftest", action="store_true")
    a = ap.parse_args()
    if a.selftest:
        return selftest()
    if not a.file:
        ap.error("file is required")
    posts = load_posts(a.file, a.csv, a.column, a.blank_split)
    if not posts:
        sys.exit("No posts found in the file.")
    report(posts, run(posts, a.max_emojis, a.max_cluster), a.json)


if __name__ == "__main__":
    main()
