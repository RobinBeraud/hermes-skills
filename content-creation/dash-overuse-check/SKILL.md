---
name: dash-overuse-check
description: Count dashes used as punctuation (em dashes, spaced hyphens, double hyphens) in a draft, flag sentences that lean on them, and help the author swap in commas, colons, parentheses or full stops. Use when a post, newsletter or script feels breathless or choppy.
version: 1.0.0
platforms: [linux, macos]
metadata:
  hermes:
    tags: [writing, style, punctuation, editing, blog, newsletter, creators]
    category: content-creation
    requires_toolsets: [terminal]
---

# Dash Overuse Check

A dash is handy: it lets you add a thought mid-sentence without planning the sentence. That is also the problem. Three dashes in one sentence make the reader hold three half-finished ideas at once, and a post full of them reads like someone talking too fast. Many readers also associate heavy dash use with machine-written text, which is a reason to check drafts you wrote with an assistant.

This skill runs a small local script that counts dashes used as punctuation (the long dash, a spaced hyphen like " - ", a double hyphen "--", a spaced en dash) and semicolons, shows how dense they are per 100 words, and lists the sentences that use them. The agent then helps the author decide which to keep and rewrites the rest.

## When to use

- A draft feels breathless, with asides stacked inside asides.
- You edited AI-generated text and want to remove the most recognisable habit.
- You want a consistent punctuation style across a newsletter or a team blog.
- You are preparing a script to be read aloud: dashes do not translate into speech, commas and full stops do.

## Requirements

- Python 3 (standard library only). No API key, no network access.
- The draft as a plain text or Markdown file. Front matter, fenced code, inline code, links, block quotes (lines starting with `>`), text inside double quotes, list bullets and horizontal rules are ignored. Hyphens inside words ("well-known") and number ranges ("10-20") are not counted.

## Usage

1. Save the draft, for example `/tmp/draft.md`.
2. Run the check:

```bash
python3 scripts/dash_check.py /tmp/draft.md
```

   Options:
   - `--max-per-100 1.0` (default): dashes per 100 words allowed before the draft is flagged. A draft is flagged when it is above this limit and has at least 3 dashes, or when any sentence has 3 or more.
   - `--json`: machine-readable output.
   - `-` instead of a file name: read standard input.
   The exit code is 1 when the draft is flagged, 0 otherwise.
3. Output: a summary line (words, dash count, density, semicolon count), and, if flagged, one line per sentence with a dash, tagged `[SINGLE]` (one dash), `[PAIR]` (two dashes, an aside) or `[STACK]` (three or more), then a `[FIX]` line.
4. The agent then follows these rules:
   - Do not ban dashes. A few well-placed ones are fine and can be part of the author's voice. Ask the author how many they want to keep, or keep the best two or three by default.
   - For `[SINGLE]`: propose a comma, a colon (if what follows explains what came before) or a full stop (if it is really a second sentence).
   - For `[PAIR]`: propose commas or parentheses around the aside, or move the aside to its own sentence.
   - For `[STACK]`: split into two or more sentences.
   - Edit a copy and change only the flagged sentences. Never change the meaning or add facts.
   - Semicolons are only reported in the summary. If there are many, mention it and offer to split those sentences, but do not edit them unless asked.
   - Run the script again and show the before/after counts.

## Example output

Fictional draft saved as `/tmp/sample_dashes.md`:

```
/tmp/sample_dashes.md: 51 words | 6 dash(es) (11.8/100 words) | 1 semicolon(s) | FLAGGED
[STACK] line 3: I tried a new editing routine this week — and honestly, it worked — then I told my friends — twice.
[PAIR] line 4: The plan - which seemed simple - changed on Tuesday.
[SINGLE] line 6: The result was calm — mostly.
[FIX] SINGLE: try a comma, a colon or a full stop. PAIR: try commas or parentheses. STACK: split into two sentences. Keep a few on purpose.
```

A calm draft prints a single line ending in `| ok`.

## Limits

- It counts marks, not quality. A pair of dashes around a good aside is fine; the script cannot judge that.
- Sentence splitting is simple (full stop, question mark, exclamation mark followed by a space), so abbreviations such as "e.g." can cut a sentence in two.
- The default limit of 1.0 per 100 words is a rule of thumb, not a standard. Raise or lower it to match the author's style.
- A spaced hyphen used for something else (for example a product name written "A - B") is counted as a dash.
- Quoted text between straight or curly double quotes is skipped, so a dash in a quotation is not flagged.
- Works on any language that uses these marks, but the advice about commas and colons is written for English.

## Testing

```bash
python3 scripts/dash_check.py --selftest
```

Prints `SELFTEST OK` when the script counts long dashes, spaced hyphens, double hyphens and semicolons, ignores code, links, quotes, bullets and hyphenated words, and flags stacked dashes and dense drafts. Also run it on the sample file above.

Tested on Hermes v1.0.2 (2026.9.24) on 2026-12-31.
