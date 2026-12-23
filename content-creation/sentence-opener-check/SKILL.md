---
name: sentence-opener-check
description: Check a draft (post, newsletter, script, caption) for sentences or paragraphs that keep starting with the same word ("I... I... I...", "Then... Then..."), then help vary the openings without changing the meaning. Use before publishing when a text sounds like a list or a drumbeat.
version: 1.0.0
platforms: [linux, macos]
metadata:
  hermes:
    tags: [writing, editing, style, blog, newsletter, scripts, creators]
    category: content-creation
    requires_toolsets: [terminal]
---

# Sentence Opener Check

Read your draft out loud. If every sentence begins with "I" or "We" or "Then", it starts to sound like a diary entry or a to-do list, even when each sentence is fine alone. This skill counts how your sentences and paragraphs begin, flags the repeats, and lets the agent help you vary them while keeping your voice.

It looks only at the first word of each sentence. It does not judge ideas, grammar or tone.

## When to use

- A draft sounds flat or "list-like" and you cannot say why.
- You write in the first person (stories, behind-the-scenes posts, newsletters) and "I" is everywhere.
- A video script or voice-over feels like a drumbeat when you read it aloud.
- You want a quick before/after check after an editing pass.

## Requirements

- Python 3 (standard library only). No API key, no network access.
- The draft as a plain text or Markdown file. Front matter, code blocks, headings, lists, quotes and tables are skipped.

## Usage

1. Save the draft, for example `/tmp/draft.md`.
2. Run:

```bash
python3 scripts/sentence_openers.py /tmp/draft.md
```

   Options:
   - `--run 3`: this many sentences in a row starting with the same word is a `[RUN]`.
   - `--para-run 3`: this many paragraphs in a row starting with the same word is a `[PARA]`.
   - `--share 0.25` and `--min-sentences 8`: if one opener starts more than this share of all sentences (and the text has enough sentences), it is a `[SHARE]`.
   - `--json`: machine-readable output. `-` instead of a file name reads standard input.
   - Exit code is 1 when something is flagged, 0 otherwise.
3. The agent then handles each flag with these rules:
   - **Keep deliberate repetition.** A repeated opening used on purpose for emphasis ("We tried. We failed. We tried again.") is a style choice. Ask the author, or leave it when the passage clearly builds on it.
   - **RUN**: keep the first sentence as is. For the others, try one of: start with the object or the place ("The third angle finally worked"), start with a time or condition ("After a week of tests, ..."), join two sentences with "and" or "because", or turn one into a question. Show the rewritten passage next to the original.
   - **PARA**: change the opening of the second or third paragraph so each one starts with its own idea, not the same connector.
   - **SHARE**: the word is simply too frequent. Rewrite only a few of the sentences, not all of them, so the voice still sounds like the author.
   - Never change facts, numbers, names or claims. Do not add filler words just to avoid a repeat.
4. Apply the edits to a copy, run the script again and show the summary lines before and after.

## Example output

Fictional draft saved as `/tmp/sample_openers.md`:

```
/tmp/sample_openers.md: 17 sentences, 6 paragraphs
Top openers: "i" x5, "then" x3, "we" x3, "today" x3, "it" x1
[RUN] line 1: 4 sentences in a row start with "i"
[RUN] line 3: 3 sentences in a row start with "then"
[RUN] line 5: 3 sentences in a row start with "we"
[PARA] line 7: 3 paragraphs in a row start with "today"
[SHARE] "i" opens 5 of 17 sentences (29%)
[FIX] 5 spot(s) to look at.
```

The agent might rewrite "I started filming last spring. I bought a cheap light. I tried three angles." as "Last spring I started filming. A cheap light was my only gear, and three angles later the setup finally worked."

## Limits

- English-style punctuation only: sentences are detected by `.`, `!` and `?` followed by a capital letter or digit. A few common abbreviations such as "Dr." are handled, others may split a sentence wrongly.
- Only the first word is compared. "The cat..." and "The plan..." count as the same opener, which is sometimes fine.
- Sentences that begin with an emoji, a hashtag or a number written in digits may be counted oddly.
- The thresholds are common-sense defaults, not rules from a study. Change them for your format (a poem or a punchy ad can repeat on purpose).
- It cannot tell whether a repeat is intentional. The decision stays with the author.

## Testing

```bash
python3 scripts/sentence_openers.py --selftest
```

The self-test checks that a sample with repeated openers is flagged (runs, paragraph starts and a dominant opener), that a varied sample passes, and that abbreviation, quote and empty-input handling work. It prints `selftest passed`.

Tested on Hermes v1.0.2 on 2026-12-23 (self-test and a run on a fictional sample file).
