---
name: script-timing-check
description: Estimate how long a video, Reel, Short or podcast script takes to say out loud, compare it to a target length, and flag sentences too long to say in one breath.
version: 1.0.0
platforms: [linux, macos]
metadata:
  hermes:
    tags: [video, script, timing, shorts, reels, podcast, creator]
    category: content-creation
    requires_toolsets: [terminal]
---

# Script Timing Check

Know whether your script fits the time slot before you press record. Gives a per-section time estimate, tells you how many words to cut, and points at sentences that are hard to say in one breath.

## When to use
- The user has a script for a Short, Reel, TikTok, YouTube video, ad read or podcast intro and a target length (for example 30, 60 or 90 seconds).
- The user says a take "ran long", or asks "how long is this script?".
- Before recording, to trim the script on purpose instead of cutting mid-take.

## Requirements
- Python 3 (standard library only). No API key, no network.
- The script saved as a plain text file, or pasted in chat (the agent saves it to a temporary file).

## Usage
1. Get the script and the target length. If the user gives a target in minutes, convert to seconds. If they do not know their speaking pace, use the default 150 words/min. Offer 130 for a calm or educational voice, 170 for energetic, fast delivery. If they have a past recording, compute the pace from it (words divided by minutes) instead of guessing.
2. Put section titles on their own lines starting with `#`, or in square brackets such as `[Hook]`. These lines are not counted as spoken words (so stage directions like `[show product]` are ignored too). Every title starts a new section.
3. Run:

```bash
python3 scripts/script_timing.py script.txt --target 60 --wpm 150
python3 scripts/script_timing.py script.txt --json          # machine-readable
cat script.txt | python3 scripts/script_timing.py -          # from stdin
python3 scripts/script_timing.py --selftest
```

Options: `--wpm` speaking pace, `--target` target seconds, `--max-sentence` word limit per sentence before it is flagged (default 25).

4. Read the result to the user in plain words: total time, which section eats the most time, the verdict (on target means within 10% of the target), and how many words to cut or add.
5. If the script is too long, propose specific cuts (repeated ideas, warm-up phrases, the longest sentences) and show the shortened text. Never change the meaning or invent claims. Re-run the script on the new version to confirm the new time. If too short, suggest where one more example or a pause would help, rather than filler.
6. For flagged long sentences, offer a version split in two. Keep the user's voice.

## Example output
```
Pace: 160 words/min | Words: 55 | Estimated: 0:22
  - Hook: 11 words, 0:04
  - Body: 39 words, 0:15
  - Call to action: 5 words, 0:02
Target 0:25: on target (-2.3s)
Hard to say in one breath:
  - [Body] 33 words: Most creators write the way they type, which means long sentences with several ideas, a co...
```

## Limits
- The estimate is arithmetic: words divided by pace, plus a small allowance for pauses (0.3 s per sentence end, 0.1 s per comma, semicolon or colon). It does not know your accent, your edits or on-screen-only moments with no speech.
- Word counting suits space-separated languages (English, French, Spanish and similar). It is not reliable for Chinese or Japanese.
- Numbers such as "2026" count as one word, though they take longer to say.
- Pace varies by person: measure your own with one timed read-through for best accuracy.

## Testing
Run `python3 scripts/script_timing.py --selftest`; it should print `selftest OK`. Also run it on any short script with `--target` and check the section word counts by hand.

Tested on Hermes 2026-11-30 (selftest and a sample three-section script, Linux, Python 3).
