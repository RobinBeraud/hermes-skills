---
name: paragraph-rhythm-check
description: Check a draft (blog post, newsletter, script, long caption) for walls of text, runs of same-length sentences and strings of one-line paragraphs, then help reshape the layout for phone reading. Use before publishing when a text looks heavy or sounds monotone.
version: 1.0.0
platforms: [linux, macos]
metadata:
  hermes:
    tags: [writing, layout, editing, blog, newsletter, mobile, creators]
    category: content-creation
    requires_toolsets: [terminal]
---

# Paragraph Rhythm Check

Most readers see your text on a phone. A 9-sentence paragraph looks like a brick there, and a page of single-line paragraphs feels like a slideshow. Separately, five sentences of the same length in a row read like a metronome. This skill measures all three with a small local script, then the agent helps you fix each spot without changing your meaning.

It checks layout and rhythm only. It does not judge whether the content is good.

## When to use

- A draft feels heavy or tiring, and you cannot say why.
- You write long newsletters or articles and want them to be easy to scan on a phone.
- Your posts are all one-liners and you suspect they feel choppy.
- You want a quick before/after number after an editing pass.

## Requirements

- Python 3 (standard library only). No API key, no network access.
- The draft as a plain text or Markdown file. Front matter, code blocks, headings, lists, quotes and tables are skipped.

## Usage

1. Save the draft, for example `/tmp/draft.md`.
2. Run:

```bash
python3 scripts/paragraph_rhythm.py /tmp/draft.md
```

   Options:
   - `--max-words 120` and `--max-sentences 6`: a paragraph above either limit is a `[WALL]`.
   - `--flat-run 4`: this many sentences in a row within 3 words of each other in length is a `[FLAT]` run (sentences under 6 words are ignored).
   - `--short-run 3`: this many one-sentence paragraphs of 12 words or fewer in a row is a `[STACCATO]` run.
   - `--json`: machine-readable output. `-` instead of a file name reads standard input.
   - Exit code is 1 when something is flagged, 0 otherwise.
3. The agent then handles each flag with these rules:
   - **WALL**: find the natural break (a change of idea, an example, a "but"). Propose a split at that point and show both halves. Do not cut mid-thought. If the paragraph is one long list in disguise, suggest a short bullet list.
   - **FLAT**: keep the sentences, vary the shape. Merge two short ones with a comma or "and", or let one run long and give the next one a few words. Do not add filler words just to change length.
   - **STACCATO**: keep the one-liners that are a real punchline or a key point. Merge the others back into a paragraph of two or three sentences.
   - Never change facts, numbers or the author's word choices beyond what the layout needs.
   - Limits are guidelines. A story paragraph of 130 words that reads well can stay; if the author says so, skip it.
4. Apply the edits to a copy, run the script again and show the before/after summary line and the list of changes.

## Example output

Fictional draft saved as `/tmp/sample_rhythm.md`:

```
/tmp/sample_rhythm.md: 125 words, 5 paragraphs, 14 sentences, avg 8.9 words/sentence (spread 5.2)
[WALL] line 3: 105 words, 9 sentences: "I started batch filming last spring and it changed how my we..."
[FLAT] line 3: 4 sentences in a row of 10-14 words
[STACCATO] line 5: 3 one-line paragraphs in a row
[FIX] 3 spot(s) to look at.
```

The agent might suggest splitting the 9-sentence paragraph after "...most ideas died in my notes app." (the problem, then the fix), and merging "Short. Really. Yes." into the paragraph that follows.

## Limits

- English-style punctuation only: sentences are detected by `.`, `!` and `?` followed by a capital letter or digit. Text in other scripts, heavy abbreviations or unusual punctuation can be split wrongly (a few common abbreviations such as "Dr." are handled).
- Word counts are approximate. Emoji and hashtags are not counted as words.
- Plain "line N" refers to the first line of the paragraph in the file.
- Thresholds are common-sense defaults, not rules backed by a study. Adjust them for your format (a script for speech, for example, naturally has short lines).
- It does not know about your platform's real layout, so what looks heavy on one site may be fine on another.

## Testing

```bash
python3 scripts/paragraph_rhythm.py --selftest
```

The self-test checks that a sample with a wall, a flat run and a staccato run is flagged, that a clean sample passes, and that abbreviation handling works. It prints `selftest passed`.

Tested on Hermes v1.0.2 on 2026-12-21 (self-test and a run on a fictional sample file).
