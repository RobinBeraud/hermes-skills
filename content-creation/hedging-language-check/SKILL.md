---
name: hedging-language-check
description: Scan a draft (blog post, newsletter, caption, video script) for hedging words and self-doubt such as "I think", "maybe", "kind of", "just", and flag sentences that stack several of them, then help the author keep only the hedges that are honest. Use when a text sounds timid or unsure of itself.
version: 1.0.0
platforms: [linux, macos]
metadata:
  hermes:
    tags: [writing, style, editing, confidence, blog, newsletter, creators]
    category: content-creation
    requires_toolsets: [terminal]
---

# Hedging Language Check

Small softeners pile up: "I think", "maybe", "kind of", "just", "sorry if this is long". One or two are normal. Ten in a short post make the author sound unsure of their own advice, and readers trust it less. This skill runs a small local script that lists every hedge with its line number and flags sentences where two or more are stacked. The agent then helps decide which ones to cut and which ones to keep.

It does not ask you to sound more certain than you are. A hedge in front of a real uncertainty is honest and should stay.

## When to use

- A draft feels apologetic or wishy-washy and you cannot say why.
- You are about to publish a how-to, a product opinion, a pitch or a bio.
- You want to check a video script before recording (hedges are even more noticeable when spoken).
- You want to keep your own list of phrases to avoid and check against it.

## Requirements

- Python 3 (standard library only). No API key, no network access.
- The draft as a plain text or Markdown file. Front matter and fenced code blocks are ignored.

## Usage

1. Save the draft, for example `/tmp/draft.md`.
2. Run the check:

```bash
python3 scripts/hedging_check.py /tmp/draft.md
```

   Options:
   - `--extra my_phrases.txt`: your own phrases, one per line (lines starting with `#` are comments). Reported as `custom`.
   - `--max-per-100 3`: density limit; above it the script prints `[FIX]` and exits with code 1 (default 3 hedges per 100 words).
   - `--json`: machine-readable output.
   - `-` instead of a file name: read from standard input.
3. Output: each hit as `[category] line N: "phrase"`, then `[STACKED]` lines for sentences with two or more hedges, then a hint per category. Categories: `self-doubt`, `softener`, `weak-intensifier`, `apology`, `custom`.
4. The agent then goes through stacked sentences first, then single hits, with these rules:
   - Show the original sentence, then one or two rewrites.
   - Ask the author, for each hedge, "Is this really uncertain?" If yes, keep it and, if possible, say why ("In my tests with three accounts, ..."). If the author does not know the answer, do not invent one.
   - Self-doubt and apologies: usually delete, and start with the point.
   - Weak intensifiers ("just", "really", "very"): usually delete; if emphasis is wanted, ask for a concrete detail.
   - Never turn an honest uncertainty into a flat claim, and never add a number, result or source the author did not give.
   - Do not touch sentences with no hit. Keep the author's voice. Quotes, jokes and product names are allowed to stay.
5. Apply the edits to a copy, run the script again, and show the before/after count and the list of changes.

## Example output

Fictional draft saved as `/tmp/sample_hedge.md`:

```
/tmp/sample_hedge.md: 68 words, 9 hedge(s), 13.2 per 100 words
[self-doubt] line 3: "i think"
[softener] line 3: "maybe"
[self-doubt] line 3: "i'm no expert"
[softener] line 3: "kind of"
[weak-intensifier] line 5: "really"
[weak-intensifier] line 5: "just"
[softener] line 5: "a little bit"
[softener] line 5: "might"
[apology] line 7: "sorry if"
[STACKED] line 3: i think, maybe -> "I think batch filming is maybe the best thing I changed this year."
[STACKED] line 3: i'm no expert, kind of -> "I'm no expert, but it kind of saved my weekends."
[STACKED] line 5: really, just -> "Honestly, I just really wanted to stop filming every day."
[STACKED] line 5: a little bit, might -> "It might be a little bit boring at first."
Hints:
  ...
[FIX] density 13.2 per 100 words is above the limit of 3.0
```

A rewrite the agent might propose: "I'm no expert, but it kind of saved my weekends." becomes "It saved my weekends." The author confirms that is true. "It might be a little bit boring at first" can stay as "It may feel boring at first", because that is a real expectation, not a reflex.

## Limits

- English only. The phrase list is short and hand-written; it will miss many hedges and flag some that are fine in context (for example "just" meaning "fair", as in "a just cause").
- Matching is on exact wording (case and apostrophe style are ignored). Rephrased hedges are not caught; use `--extra`.
- A sentence is detected with a simple punctuation rule, so abbreviations such as "e.g." can split a sentence early.
- A low count does not mean the text is confident or good. The density limit is a rule of thumb, not a standard.
- Hints are advice, not rules; the author decides.

## Testing

```bash
python3 scripts/hedging_check.py --selftest
```

Prints `SELFTEST OK` when the script finds hedges in a bad sample (including curly apostrophes), prefers the longest matching phrase, ignores code blocks and front matter, finds stacked hedges, reports nothing on a clean sample, respects whole-word matching and loads custom phrases. Also run it on the sample file above.

Tested on Hermes v1.0.2 (2026.9.24) on 2026-12-22.
