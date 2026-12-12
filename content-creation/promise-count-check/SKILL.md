---
name: promise-count-check
description: Checks that a number promised in a title or intro ("7 tips", "Top 5") matches the items actually delivered in a post, newsletter or script, and reports skipped or repeated numbers. Use before publishing any list-style content.
version: 1.0.0
platforms: [linux, macos]
metadata:
  hermes:
    tags: [content-creation, editing, listicle, quality-check, blog]
    category: content-creation
    requires_toolsets: [terminal]
---

# Promise Count Check

Readers notice when a title says "7 tips" and the post has six. This skill counts the items in a draft and compares them with the number promised in the title.

## When to use

- Before publishing a list-style blog post, newsletter, video script or carousel text.
- After editing a draft where you added, removed or merged points.
- When a title was written first and the content changed afterwards.

## Requirements

- Python 3 (standard library only). No API key, no network.
- The draft saved as a text or Markdown file.

## Usage

1. Save the draft to a file, for example `draft.md`. The first line should be the title (a leading `#` is fine).
2. Run:

```bash
python3 scripts/promise_count.py draft.md
```

3. To test a different title without editing the file:

```bash
python3 scripts/promise_count.py draft.md --title "Five Ways to Plan Your Week"
```

4. For machine-readable output add `--json`.

What it recognises:

- Promises in the title: a digit or a number word from two to fifty (`7`, `seven`), followed by up to three words and a common noun (tips, ways, steps, reasons, mistakes, ideas, lessons, and similar), or `Top N`.
- Items in the body: numbered lists (`1.` or `1)`), numbered headings (`## 3. Title`), and labels such as `Tip 3:` or `Step 3`.

Exit code is 0 for MATCH or NO_PROMISE, 1 otherwise.

Agent instructions:

- Run the script, then report the verdict in plain words.
- On MISMATCH, offer two fixes: change the title number, or add/remove an item. Never invent a new point yourself without asking the author; suggest what the missing point could be and let them decide.
- On CANNOT_COUNT (the points are plain paragraphs), count them by reading the draft and say that the count was manual.

## Example output

```
Title: 5 Ways to Grow Your Newsletter
Promise: 5 Ways
  found 4 item(s) as numbered list (line 5)
Verdict: MISMATCH
  - Title promises 5; closest structure (numbered list, line 5) has 4 (-1). Fix the title or the list.
```

## Limits

- Only counts numbered structures. Plain bullets and unlabelled paragraphs are not counted (verdict CANNOT_COUNT).
- Does not judge whether items are good or distinct, only how many there are.
- English nouns and number words only. Digits work in any language, but the noun must be in the built-in English list.
- Several numbered lists in one post: it passes if any one of them matches, so a stray matching list can hide a wrong one. Read the "found" lines.
- A title with an unrelated number ("3 years of blogging") may be read as a promise only if a listed noun follows it.

## Testing

```bash
python3 scripts/promise_count.py --selftest
```

Prints `selftest OK` when the matching, mismatch, skipped-number, label and no-promise cases all behave as expected.

Tested on Hermes v1.0.2 on 2026-12-12 (selftest plus a sample draft with a 5-vs-4 mismatch).
