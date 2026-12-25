---
name: spelling-consistency-check
description: Scan a draft (blog post, newsletter, caption, script) for small inconsistencies such as doubled words, mixed US/UK spelling, one term written several ways, inconsistent capitals in brand names, mixed Oxford comma style and mixed apostrophes, then help the author pick one style. Use before publishing or when several people or tools touched the same text.
version: 1.0.0
platforms: [linux, macos]
metadata:
  hermes:
    tags: [writing, editing, proofreading, style, consistency, blog, newsletter, creators]
    category: content-creation
    requires_toolsets: [terminal]
---

# Spelling Consistency Check

A spell checker catches typos. It does not notice that you wrote "color" in paragraph one and "colour" in paragraph six, "email" and "e-mail" in the same post, or "YouTube" and "Youtube" three lines apart. Readers notice, and it looks careless. This skill runs a small local script that lists these mismatches with line numbers, then the agent helps the author choose one style and apply it.

The script reports. It never rewrites your file.

## When to use

- A draft was pasted together from notes, an AI assistant, a guest author or an old post.
- You publish for one audience (US or UK English) and want the text to match.
- You write about brands, tools or platforms and want their names spelled the same way every time.
- Last read-through before publishing a post, newsletter, video script or caption batch.

## Requirements

- Python 3 (standard library only). No API key, no network access.
- The draft as a plain text or Markdown file. Front matter, fenced code, inline code, URLs and e-mail addresses are ignored.

## Usage

1. Save the draft, for example `/tmp/draft.md`.
2. Run the check:

```bash
python3 scripts/consistency_check.py /tmp/draft.md
```

   Options:
   - `--ignore YouTube "set-up"`: terms to skip (a name you spell on purpose in two ways, a quote).
   - `--json`: machine-readable output.
   - `-` instead of a file name: read from standard input.
   - Exit code is 0 when nothing is found and 1 when something is flagged.
3. Output: one line per finding, `[kind] line N: details`, then a hint per kind and a `[FIX]` or `[OK]` summary. Kinds:
   - `doubled-word`: "the the", also across a line break ("had had" and "that that" are allowed).
   - `us-uk`: both American and British spellings of the listed words appear.
   - `variant`: the same term written in more than one way (email / e-mail, livestream / live stream, and automatically any "word-word" / "word word" / "wordword" trio found in the text).
   - `case`: the same word with different capitals in the middle of sentences (YouTube / Youtube). Headings and sentence starts are skipped.
   - `oxford-comma`: lists with and without a comma before the final "and" or "or".
   - `apostrophe`: straight (') and curly (’) apostrophes mixed.
4. The agent then handles the findings with these rules:
   - Go through one kind at a time. For each, show the exact lines involved and ask which style the author wants. If the author has no preference, suggest the one that already appears most often, and say that is the reason.
   - For US/UK, ask the audience first. Do not switch the author's variety without asking.
   - For case findings, confirm the official spelling of the brand with the author. Do not guess; if unsure, say so.
   - Apply changes to a copy of the file, only on the flagged items. Do not reword anything else, and keep quotes from other people unchanged.
   - Ask whether to remember the decision (for example in a small style note: "US spelling, Oxford comma, email without hyphen") so the next draft can follow it.
5. Run the script again on the corrected copy and report the before/after number of findings and the list of changes made.

## Example output

Fictional draft saved as `/tmp/sample_consistency.md`:

```
[doubled-word] line 3: the the
[us-uk] line 3: US: favorite (line 3), organize (line 5) | UK: colour (line 3)
[apostrophe] line 4: straight apostrophes (first on line 4) and curly ones (first on line 6)
[variant] line 4: "email" (line 4, x1) vs "e-mail" (line 4, x1)
[oxford-comma] line 6: with comma: "tips, tricks, and tools" (line 6); without: "Monday, Tuesday and Wednesday" (line 6)
[case] line 7: "YouTube" (line 7, x1) vs "Youtube" (line 7, x1)
[variant] line 8: "livestream" (line 8, x1) vs "live stream" (line 8, x1)
Hints:
  ...
[FIX] 7 inconsistencies found in /tmp/sample_consistency.md
```

The agent might answer: "Your text mixes American and British spelling (favorite, organize, colour). Which do you want? Most of your words are American, so I would change 'colour' to 'color'."

## Limits

- English only. The US/UK list and the variant list are short and hand-written; many pairs are not covered, and a few ambiguous words (for example "practice", "license", "program") are deliberately skipped.
- The case check flags any word that appears mid-sentence with two different capitalisations. It cannot tell a product name from a common word, so some hits are fine (for example "Apple" the brand and "apple" the fruit).
- The Oxford comma check only looks at lists of three single words. Longer items are not examined.
- Sentence starts are guessed from punctuation, so abbreviations may cause rare false alarms.
- A clean result does not mean the text is correct or well written; it only means the checked kinds of mismatch were not found.

## Testing

```bash
python3 scripts/consistency_check.py --selftest
```

Prints `SELFTEST OK` when the script finds every kind of problem in a bad sample, reports nothing on a clean sample (including ignored code blocks and URLs), respects `--ignore`, ignores front matter, reports the right line for a doubled word, catches a doubled word across a line break and allows "had had". Also run it on the sample file above and check that it exits with code 1, and on a clean text to check for exit code 0.

Tested on Hermes v1.0.2 (2026.9.24) on 2026-12-25.
