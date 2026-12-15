---
name: reader-focus-check
description: Measures how much a draft talks about the writer (I, my, we) versus the reader (you, your) and points at paragraphs that never address the reader. Use before publishing a blog post, newsletter, caption or video script.
version: 1.0.0
platforms: [linux, macos]
metadata:
  hermes:
    tags: [writing, editing, blog, newsletter, audience, content-creation]
    category: content-creation
    requires_toolsets: [terminal]
---

# Reader Focus Check

Counts how often a draft says "I / my / we / our" compared with "you / your", lists the paragraphs that talk only about the writer, and lets the agent suggest where to turn the point toward the reader.

## When to use

- You finished a blog post, newsletter, LinkedIn post or video script and want to know if it speaks to the reader or mostly about you.
- A post got little response and you suspect it reads like a diary.
- You want to compare two drafts, or your recent posts, on the same simple measure.

## Requirements

- Python 3 (standard library only). No API key, no network.
- A draft saved as .txt or .md, in English. The word lists are English only.

## Usage

1. Ask for the draft file path, or save pasted text to a `.txt` file in a temp folder.
2. Run:

```bash
python3 scripts/reader_focus.py draft.md
python3 scripts/reader_focus.py draft.md --json
```

3. Explain the result in plain language:
   - Give the two rates (writer words and reader words per 100 words) and the count of sentences that start with "I/we" versus "you".
   - For each paragraph listed as writer-only, quote its first words and suggest ONE way to turn it toward the reader (for example: state what the reader can do with the story, or end it with a question to them).
   - Do not claim an ideal ratio. Say that personal stories and first-person essays are legitimately writer-heavy, and that the numbers only show where to look.
4. Do not rewrite the draft unless asked. If asked, keep the author's voice and facts.

## Example output

```
Words: 59 | Paragraphs: 4 | Sentences: 7
Writer words (I/me/my/we/our): 10 (16.9 per 100 words)
Reader words (you/your): 3 (5.1 per 100 words)
Sentences starting with I/we/my/our: 4 | starting with you: 2
Paragraphs about the writer only (25+ words, no 'you'):
  #2 (8 writer words): I started the week by cleaning my desk. I then wrote my plan and I sen...
```

(Output from the built-in sample, a tiny made-up text.)

## Limits

- It counts words, not meaning. "You" used generically ("you never know") counts as addressing the reader, and a reader can be addressed without the word "you" (imperatives like "Try this").
- "We" can mean writer plus reader; it is counted as a writer word, so inclusive writing may look more writer-heavy than it is.
- Text inside quotes is counted like any other text.
- Code blocks, inline code, URLs and Markdown markers are ignored; headings count as sentences.
- English only. The 25-word threshold for "writer-only" paragraphs is a convenience, not a rule.

## Testing

```bash
python3 scripts/reader_focus.py --selftest     # prints "selftest OK"
```

Status: tested. Tested on Hermes v1.0.2 on 2026-12-15 with the built-in selftest and one small .txt file in JSON mode.
