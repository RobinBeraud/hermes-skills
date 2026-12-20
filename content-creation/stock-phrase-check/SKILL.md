---
name: stock-phrase-check
description: Scan a draft (blog post, newsletter, caption, video script) for stock phrases, hype words and empty transitions such as "in today's fast-paced world" or "let's dive in", then help rewrite each one with something specific. Use before publishing when a text feels generic.
version: 1.0.0
platforms: [linux, macos]
metadata:
  hermes:
    tags: [writing, style, cliches, editing, blog, newsletter, creators]
    category: content-creation
    requires_toolsets: [terminal]
---

# Stock Phrase Check

Some phrases show up in so many posts that readers stop seeing them: openers like "in today's fast-paced world", hype like "game-changer", transitions like "it's important to note that". They add words and take away your voice. This skill runs a small local script that lists them with line numbers, then the agent helps you replace each one with something only you could write.

It is a style aid, not an "AI detector". Plenty of humans write these phrases, and the script cannot tell who wrote a text.

## When to use

- A draft reads fine but generic, and you cannot say why.
- You used a writing assistant and want to strip the stock wording from its output.
- You are about to publish a newsletter, article, video script or long caption.
- You want to keep a personal "never write this" list and check against it.

## Requirements

- Python 3 (standard library only). No API key, no network access.
- The draft as a plain text or Markdown file. Front matter and code blocks are ignored.

## Usage

1. Save the draft, for example `/tmp/draft.md`.
2. Run the check:

```bash
python3 scripts/stock_phrases.py /tmp/draft.md
```

   Options:
   - `--extra my_phrases.txt`: your own phrases, one per line (lines starting with `#` are comments). They are reported as `custom`.
   - `--max-per-100 1.5`: density limit; above it the script prints `[FIX]` and exits with code 1 (default 1.5 phrases per 100 words).
   - `--json`: machine-readable output.
   - `-` instead of a file name: read from standard input.
3. The output lists each hit as `[category] line N: "phrase"`, then phrases used more than once (`[REPEAT]`) and a hint per category. Categories: `opener`, `hype`, `empty-transition`, `vague-filler`, `engagement-bait`, `custom`.
4. The agent then goes hit by hit, with these rules:
   - Show the original sentence, then offer one or two rewrites.
   - Openers: start with the first concrete thing (a fact, a moment, the reader's problem).
   - Hype words: ask the author for the real detail behind the claim (what happened, how much, for whom) and use it. If the author has none, cut the claim. Never invent a number or a result.
   - Empty transitions and filler: usually delete; check that the sentence still works.
   - Engagement bait: keep the request if it is genuine, but phrase it in the author's own words and say what the reader gets.
   - Keep the author's voice; do not rewrite sentences with no hit.
   - Some hits are fine in context (a quote, a joke, a product name). Skip those if the author says so.
5. Apply the edits to a copy, run the script again and compare the density. Show the user the before/after count and the list of changes.

## Example output

Fictional draft saved as `/tmp/sample_stock.md`:

```
/tmp/sample_stock.md: 84 words, 10 stock phrase(s), 11.9 per 100 words
[opener] line 3: "in today's fast-paced world"
[hype] line 3: "game-changer"
[opener] line 3: "when it comes to"
[empty-transition] line 3: "it's important to note that"
[empty-transition] line 7: "let's dive in"
[hype] line 7: "unlock the power of"
[hype] line 7: "seamlessly"
[empty-transition] line 7: "at the end of the day"
[vague-filler] line 7: "a variety of"
[empty-transition] line 7: "let's dive into"
Hints:
  empty-transition: Delete it; the sentence usually works without it.
  hype: Replace with the specific result or detail that made you want to say it.
  opener: Start with the first concrete thing: a fact, a scene, or the reader's problem.
  vague-filler: Say what, how many or how; or shorten ("in order to" -> "to").
[FIX] density 11.9 per 100 words is above the limit of 1.5
```

A rewrite the agent might propose: "In today's fast-paced world, short video is a game-changer." becomes "Short video is how most people now find a new recipe", but only if the author confirms that is true for their audience.

## Limits

- English only. The phrase list is short and hand-written; it will miss many clichés and flag a few that are fine in context.
- Matching is on exact wording (case and apostrophe style are ignored). Rephrased clichés are not caught; use `--extra` to add more.
- A low count does not mean the text is good, and a high count does not mean it was machine-written.
- Word counts ignore code blocks and front matter but include everything else.
- Hint texts are advice, not rules; the author decides.

## Testing

```bash
python3 scripts/stock_phrases.py --selftest
```

Prints `SELFTEST OK` when the script finds phrases in a bad sample (including curly apostrophes and repeats), ignores code blocks, reports nothing on a clean sample, respects whole-word matching and loads custom phrases. Also run it on the sample file above.

Tested on Hermes v1.0.2 (2026.9.24) on 2026-12-20.
