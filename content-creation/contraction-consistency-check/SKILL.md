---
name: contraction-consistency-check
description: Detect drafts that mix contractions ("don't", "I'm") with full forms ("do not", "I am") and help the author settle on one voice, casual or formal. Use when a post, newsletter or script sounds uneven in tone.
version: 1.0.0
platforms: [linux, macos]
metadata:
  hermes:
    tags: [writing, style, tone, editing, blog, newsletter, creators]
    category: content-creation
    requires_toolsets: [terminal]
---

# Contraction Consistency Check

A sentence like "I don't plan every post. I am not a fan of rigid calendars." is correct, but the voice wobbles: first a friend talking, then a memo. Readers rarely notice why, they just feel the text is less natural. Mixing both styles is one of the most common reasons a draft does not sound like one person.

This skill runs a small local script that counts contracted forms (don't, it's, we're) and full forms that could be contracted (do not, it is, we are), tells you which voice the draft actually has, and lists the spots that go against it. The agent then helps the author pick a voice on purpose and fix the outliers.

## When to use

- A draft sounds casual in one paragraph and stiff in the next.
- Several people edited the same text (a guest post, a team newsletter).
- You want to match a brand voice: friendly (contractions) or formal (no contractions).
- You are turning a written article into a spoken script, where contractions usually sound better.

## Requirements

- Python 3 (standard library only). No API key, no network access.
- The draft as a plain text or Markdown file. Front matter, fenced code, inline code, links, hashtags/mentions, block quotes (lines starting with `>`) and text inside straight double quotes are ignored, so quoted speech keeps its own voice.

## Usage

1. Save the draft, for example `/tmp/draft.md`.
2. Run the check:

```bash
python3 scripts/contraction_check.py /tmp/draft.md
```

   Options:
   - `--target auto` (default): only flag a draft that is mixed (between 25% and 75% contracted).
   - `--target casual`: flag anything that is not clearly contracted (75% or more).
   - `--target formal`: flag anything that is not clearly uncontracted (25% or less).
   - `--json`: machine-readable output.
   - `-` instead of a file name: read standard input.
   The exit code is 1 when the draft does not match the target, 0 otherwise.
3. Output: a summary line (counts, share of contracted forms, detected voice), then one line per outlier, tagged `[FULL]` (a full form to contract, with the suggestion) or `[SHORT]` (a contraction to write out), then a `[FIX]` line.
4. The agent then follows these rules:
   - Ask the author which voice they want if it is not obvious (audience, platform, past posts). Do not decide for them. Casual suits most social posts, newsletters and video scripts; formal suits reports, legal or institutional pages.
   - Edit only the flagged outliers, on a copy. Do not touch the rest of the text.
   - Keep deliberate emphasis: "I do not agree" can be stronger than "I don't agree". Leave those and list them for the author as kept on purpose.
   - Keep full forms where a contraction would be awkward or ambiguous, such as at the end of a clause ("Yes, it is.").
   - Run the script again and show the before/after counts and the list of changes.

## Example output

Fictional draft saved as `/tmp/sample_contractions.md`:

```
/tmp/sample_contractions.md: 31 words | 3 contracted, 3 full form(s) | 50% contracted | reads as mixed (target: auto)
[FULL] line 3: "I am" -> "I'm" in: I don't plan every post. I am not a fan of rigid calendars.
[FULL] line 5: "cannot" -> "can't" in: It's easy to start, but you cannot skip the review. We're done when it is clear.
[FULL] line 5: "it is" -> "it's" in: It's easy to start, but you cannot skip the review. We're done when it is clear.
[FIX] pick the contracted voice: contract the 3 full form(s) above, unless one is there for emphasis
```

With `--target formal` the same draft lists the three contractions (`don't`, `It's`, `We're`) as `[SHORT]` lines instead.

## Limits

- English only. The list of forms is built in and covers common pairs (negations, and pronouns with am/is/are/will/have/would). It does not cover everything (for example "should have" or "who is").
- It counts words, not meaning. "It's" can mean "it is" or "it has", "I would" and "I had" both become "I'd", and the script does not tell them apart.
- Contractions with `'s` are only counted after a small set of pronouns, so possessives like "Alice's video" are not counted.
- Some drafts are short enough that the percentage means little: with 2 or 3 forms in total, read the lines rather than the number.
- The 25% / 75% thresholds are a rule of thumb. Neither voice is better in general; the point is that the choice is deliberate.

## Testing

```bash
python3 scripts/contraction_check.py --selftest
```

Prints `SELFTEST OK` when the script counts contracted and full forms correctly, ignores code, links, quotes and possessives, handles curly apostrophes, and applies the auto, casual and formal targets as described. Also run it on the sample file above.

Tested on Hermes v1.0.2 (2026.9.24) on 2026-12-30.
