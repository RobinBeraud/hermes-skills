---
name: emphasis-overuse-check
description: Count exclamation marks, ALL-CAPS words, bold spans and stacked punctuation (!!!, ?!) in a draft and help the author keep emphasis only where it earns attention. Use when a post, caption, newsletter or script feels like it is shouting.
version: 1.0.0
platforms: [linux, macos]
metadata:
  hermes:
    tags: [writing, style, editing, tone, blog, newsletter, creators]
    category: content-creation
    requires_toolsets: [terminal]
---

# Emphasis Overuse Check

Emphasis works by contrast. When every other sentence ends with "!", has a word in CAPS or a bold phrase, nothing stands out any more and the text reads like an advert. This skill runs a small local script that counts those signals, shows where they are, and flags the sentences that stack two of them. The agent then helps the author decide which few to keep.

It does not ask for a flat, boring tone. A cheerful newsletter can keep its exclamation marks; the point is to choose them.

## When to use

- A draft feels loud or "salesy" and you cannot say why.
- Before posting a caption, newsletter, launch announcement or video description.
- You bold a lot while writing and want to see how much of the text it covers.
- You want a quick before/after number after editing.

## Requirements

- Python 3 (standard library only). No API key, no network access.
- The draft as a plain text or Markdown file. Front matter, fenced code blocks, inline code, links and hashtags/mentions are ignored.

## Usage

1. Save the draft, for example `/tmp/draft.md`.
2. Run the check:

```bash
python3 scripts/emphasis_check.py /tmp/draft.md
```

   Options:
   - `--max-excl 1.5`: exclamation marks allowed per 100 words (default 1.5).
   - `--max-caps 1.0`: ALL-CAPS words allowed per 100 words (default 1.0).
   - `--max-bold-pct 15`: share of words inside bold spans, in percent (default 15).
   - `--allow-caps my_words.txt`: extra ALL-CAPS words that are fine (brand names, acronyms), one per line, `#` for comments. A short built-in list of common acronyms (FAQ, SEO, CTA, USA...) is already accepted.
   - `--json`: machine-readable output.
   - `-` instead of a file name: read standard input.
   The exit code is 1 when a limit is exceeded, 0 otherwise.
3. Output: a summary line, then `[exclamation]` (count per line), `[caps]`, `[bold]`, `[stacked]` (`!!!`, `?!`), `[LOUD]` (a sentence with two or more signals) and `[FIX]` lines for each exceeded limit.
4. The agent then works through the result with these rules:
   - Start with `[LOUD]` and `[stacked]` lines: show the original sentence and one or two calmer rewrites.
   - Ask the author which one or two moments in the whole piece deserve emphasis, and keep those. Do not decide for them.
   - Replace a shouted word with a concrete detail if the author supplies one. Never invent a fact, number or result to justify the energy.
   - Bold: keep it for the few phrases a skimming reader must not miss (a date, a deadline, a warning). Long bold sentences usually mean the bold is doing the job of a heading.
   - Leave quotes, brand names, product names and jokes alone. Do not touch lines with no hit.
   - Apply edits to a copy, run the script again and show the before/after numbers and the list of changes.

## Example output

Fictional draft saved as `/tmp/sample_emphasis.md`:

```
/tmp/sample_emphasis.md: 55 words | 6 exclamation mark(s) (10.9/100) | 2 ALL-CAPS word(s) (3.6/100) | 3 bold span(s) (29.1% of words) | 2 stacked mark(s) | 1 ellipsis
[exclamation] line 3: 5
[exclamation] line 5: 1
[caps] line 3: NEED
[caps] line 3: AMAZING
[bold] line 5: "Start with water." (3 words)
[bold] line 5: "stretch for five minutes" (4 words)
[bold] line 5: "write down three things you want to finish today" (9 words)
[stacked] line 3: !!!
[stacked] line 5: ?!
[LOUD] line 3: You NEED to try it!
[LOUD] line 3: I wake up at six and it is AMAZING!
[FIX] exclamation marks 10.9 per 100 words, limit 1.5
[FIX] ALL-CAPS words 3.6 per 100 words, limit 1.0
[FIX] bold covers 29.1% of words, limit 15.0%
```

A rewrite the agent might propose: "This changed my life!!!" becomes "This changed my mornings." only if the author confirms it is true; "You NEED to try it!" becomes "Try it for a week." The author keeps one exclamation mark for the one line they are really excited about.

## Limits

- English-oriented. ALL-CAPS detection needs three or more letters and ignores a short built-in acronym list; unknown acronyms will be flagged (use `--allow-caps`).
- Bold is detected for `**text**` and `__text__` only, not HTML tags. Italics are not checked.
- The default limits are rules of thumb, not standards; some genres (kids' content, event promos) legitimately use more energy.
- Sentence splitting is a simple punctuation rule, so abbreviations such as "e.g." can split a sentence early.
- A low count does not mean the text is good, only that it is quiet.

## Testing

```bash
python3 scripts/emphasis_check.py --selftest
```

Prints `SELFTEST OK` when the script counts exclamation marks, caps words, bold spans and stacked marks in a loud sample, ignores code blocks, links, hashtags and accepted acronyms, respects `--allow-caps` style words, reports nothing on a calm sample and does not confuse snake_case or multiplication with bold. Also run it on the sample file above.

Tested on Hermes v1.0.2 (2026.9.24) on 2026-12-28.
