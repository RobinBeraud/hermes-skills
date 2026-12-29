---
name: vague-quantity-check
description: Find vague amounts, sizes, time words and unmeasured results ("a lot of", "huge", "recently", "much better") in a draft and help the author replace them with real numbers, dates or names. Use when a post, newsletter or script sounds impressive but says little.
version: 1.0.0
platforms: [linux, macos]
metadata:
  hermes:
    tags: [writing, style, editing, specificity, blog, newsletter, creators]
    category: content-creation
    requires_toolsets: [terminal]
---

# Vague Quantity Check

"A lot of people asked", "huge growth", "I tried it for a while", "much better results". These phrases feel natural to write, but a reader cannot picture any of them. Specific details (12 messages, a 3 March launch, views going from 410 to 1,950) make a post believable and memorable.

This skill runs a small local script that lists every vague amount, size, time word and unmeasured result in a draft, grouped by type. The agent then asks the author for the real detail, case by case.

It never fills the gap itself. If the author does not have the number, the honest fix is to say so or to cut the claim.

## When to use

- A draft sounds enthusiastic but you cannot say what actually happened.
- Before publishing a case study, a "what I learned" post, a newsletter or a video script.
- You want to make a "results" claim more credible without exaggerating.
- You want a before/after count once you have edited.

## Requirements

- Python 3 (standard library only). No API key, no network access.
- The draft as a plain text or Markdown file. Front matter, fenced code blocks, inline code, links, hashtags/mentions and block quotes (lines starting with `>`) are ignored.

## Usage

1. Save the draft, for example `/tmp/draft.md`.
2. Run the check:

```bash
python3 scripts/vague_check.py /tmp/draft.md
```

   Options:
   - `--max-per-100 3`: vague terms allowed per 100 words (default 3.0).
   - `--allow my_phrases.txt`: phrases that are fine in your text (lowercase, one per line, `#` for comments), for example `big`.
   - `--json`: machine-readable output.
   - `-` instead of a file name: read standard input.
   The exit code is 1 when the limit is exceeded, 0 otherwise.
3. Output: a summary line, one line per hit tagged `[amount]`, `[size]`, `[time]` or `[result]` with the line number and the sentence, then `[FIX]` and `[ASK]` lines when the limit is exceeded.
4. The agent then works through the result with these rules:
   - Go category by category. For each hit, show the sentence and ask the matching question: how many, how big, when, how much better.
   - Use only what the author answers. Never invent a number, date or result. If the author says "I did not measure it", rewrite honestly ("I did not track the views, but replies doubled in my inbox" only if that is true) or cut the claim.
   - A vague word is sometimes right. "A few friends" in a story is fine; a business claim is not. Leave jokes, quotes and storytelling alone and tell the author which hits were kept on purpose.
   - Prefer a real range or a comparison over false precision: "about a third of replies" only if the author really counted.
   - Apply edits to a copy, run the script again and show the before/after counts and the list of changes.

## Example output

Fictional draft saved as `/tmp/sample_vague.md`:

```
/tmp/sample_vague.md: 60 words | 8 vague term(s) (13.3/100) | amount 3, size 1, time 3, result 1
[time] line 3: "a long time" in: I have been making videos for a long time, and recently a lot of people asked how I plan them.
[amount] line 3: "a lot of" in: I have been making videos for a long time, and recently a lot of people asked how I plan them.
[time] line 3: "recently" in: I have been making videos for a long time, and recently a lot of people asked how I plan them.
[size] line 4: "huge" in: Many creators say batching is a huge win, and my results got much better.
[amount] line 4: "many" in: Many creators say batching is a huge win, and my results got much better.
[result] line 4: "much better" in: Many creators say batching is a huge win, and my results got much better.
[amount] line 5: "several" in: Last month I filmed 4 videos in one day. Several of them did well.
[time] line 6: "soon" in: I will share the full template soon.
[FIX] 13.3 vague terms per 100 words, limit 3.0
[ASK] amount (3): how many? give a number, a range you counted, or a name
[ASK] size (1): how big? give a measurement, a before/after, or a comparison
[ASK] time (3): when? give a date, a month or a duration
[ASK] result (1): how much better? give the real figure, or say you did not measure it
```

A rewrite the agent might propose after the author answers: "a lot of people asked" becomes "7 people asked" (author counted 7 messages); "soon" becomes "on Friday". For "much better results", the author says there are no measurements, so the sentence becomes "I feel less rushed on filming days."

## Limits

- English only. The phrase lists are built in and short; they miss many vague words and may flag some that are fine in context (the `--allow` file helps).
- It matches words, not meaning: "big" in "Big Sur" or "major" in "a major key" will be flagged.
- A number next to "several", "many", "a few", "multiple" or "various" makes the hit disappear, even if the sentence is still vague.
- The limit of 3 per 100 words is a rule of thumb. Narrative writing legitimately uses more.
- The script cannot know the facts. A clean result does not mean the claims are true.

## Testing

```bash
python3 scripts/vague_check.py --selftest
```

Prints `SELFTEST OK` when the script flags amount, size, time and result words in a vague sample, ignores code, links, hashtags and block quotes, reports nothing on a concrete sample, honours the allow list and exceeds the limit only when it should. Also run it on the sample file above.

Tested on Hermes v1.0.2 (2026.9.24) on 2026-12-29.
