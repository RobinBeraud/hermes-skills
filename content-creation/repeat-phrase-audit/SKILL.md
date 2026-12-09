---
name: repeat-phrase-audit
description: Finds the phrases, openings and closing lines you repeat across several of your posts, scripts or newsletters, and suggests fresh alternatives. Use when your content starts to feel samey.
version: 1.0.0
platforms: [linux, macos]
metadata:
  hermes:
    tags: [writing, content, editing, style, newsletter]
    category: content-creation
    requires_toolsets: [terminal]
---

# Repeat Phrase Audit

Readers notice when every post opens with the same line and ends with the same sign-off, even if you don't. This skill reads a batch of your past posts and shows exactly which phrases keep coming back, then helps you vary them.

## When to use

- You publish regularly (posts, newsletters, video scripts) and feel you are repeating yourself.
- Before a content refresh: you want to know your verbal habits.
- You want to keep a recognisable sign-off but drop accidental tics.

## Requirements

- Python 3 (standard library only). No API key, no network.
- Your posts saved as `.txt` or `.md` files, one post per file, in one folder. At least 3 posts is useful, 10 or more is better.

## Usage

1. Ask the user for the folder (or files) holding their posts. If they only have the text, save each post to its own file in a scratch folder first.
2. Run the script from the skill folder:

```bash
python3 scripts/repeat_phrases.py ./my_posts
python3 scripts/repeat_phrases.py ./my_posts --min-posts 4 --max-words 8
python3 scripts/repeat_phrases.py post1.md post2.md post3.md --json
```

Options: `--min-posts` (how many different posts a phrase must appear in, default 3), `--min-words` / `--max-words` (phrase length, default 3 to 6), `--top` (rows per section, default 15), `--json`.

3. Read the three sections of the result: repeated phrases, repeated openings (first words of the first sentence), repeated closings (last words of the last sentence).
4. Report back to the user in plain language:
   - Separate intentional signatures (a sign-off they chose on purpose) from accidental tics (filler openers, stock phrases). Ask which is which if unclear; do not decide for them.
   - For each accidental tic, give 2 or 3 alternative phrasings written in the user's own tone, based on their posts. Do not copy text from other writers.
   - Never invent counts. Quote only numbers the script printed.
5. Offer to rewrite the first and last lines of one or two recent posts as a demonstration.

## Example output

```
Posts analysed: 4 (a phrase counts if it appears in at least 3 different posts)

Phrases:
  3/4 posts  "happy monday everyone"
  3/4 posts  "drop a comment below"

Opening words (first sentence):
  3/4 posts  "happy monday everyone"

Closing words (last sentence):
  3/4 posts  "a comment below"
```

(Posts above are made-up sample text.)

## Limits

- It matches exact wording after lowercasing; it does not catch the same idea said in different words.
- Very common word combinations can show up even though they are normal English. Judge each one.
- Files are read as plain text: formatting, emojis and hashtags are mostly ignored.
- Works best on English and other space-separated languages; no stemming.
- Counts are per post, not per occurrence, so a phrase used five times in a single post counts once.

## Testing

Run `python3 scripts/repeat_phrases.py --selftest`; it must print `SELFTEST OK`. A second check with a small folder of made-up posts was also run and listed the expected repeated phrases.

Tested on Hermes 2026-12-09 (script selftest and a 4-file sample folder, Linux).
