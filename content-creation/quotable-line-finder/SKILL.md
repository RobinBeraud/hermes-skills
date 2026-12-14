---
name: quotable-line-finder
description: Find short, self-contained, quotable lines in a video transcript, subtitle file or article, then turn the best ones into quote cards, post hooks or clip ideas with the exact wording kept intact.
version: 1.0.0
platforms: [linux, macos]
metadata:
  hermes:
    tags: [quotes, transcript, repurposing, social-media, creators]
    category: content-creation
    requires_toolsets: [terminal]
---

# Quotable Line Finder

A long video, podcast or article usually contains a handful of sentences that work on their own: short, clear, and understandable without the rest. Finding them by rereading everything is slow. This skill uses a small local script to shortlist candidates, then the agent reads them, picks the real keepers and proposes how to reuse them (quote card text, post opener, clip timestamp idea) without altering what was actually said.

## When to use

- You have a transcript or subtitle file (.txt, .md, .srt, .vtt) and want pull quotes for social posts.
- You want a clip idea list: which sentence deserves its own 20-second cut.
- You are repurposing a long article into a thread or a carousel and need strong one-liners.

## Requirements

- Python 3 (standard library only). No API key, no network.
- A text, Markdown, SRT or VTT file that you own or have the right to quote.

## Usage

1. Ask the user for the file path, the platform they want to post on, and whether the speaker is the user or a guest (a guest's words need their consent and credit).
2. Run the shortlist script:

```bash
python3 scripts/quote_finder.py transcript.srt --top 12
```

   Options: `--min-words 6` and `--max-words 22` (length window), `--top N` (how many to print). Subtitle numbers, timestamps and simple tags are removed automatically.
3. The script only ranks by simple signals: a sentence of comfortable length, a contrast ("not X, but Y"), direct advice, no filler words, and no opening word that points back to earlier context ("This", "It", "But"). It cannot judge truth, tone or meaning.
4. Read every candidate in context in the source file. Drop any line that:
   - is only true with the previous sentence ("this is why" style),
   - contains a number or claim that the speaker did not support (the script flags numbers with "verify it"),
   - is a joke or sarcasm that reads as sincere once isolated,
   - quotes a guest who has not agreed to be quoted.
5. For each kept line, propose in this format:
   - Exact quote (verbatim, only trim filler words at the very edges and mark any cut with an ellipsis).
   - Where it comes from (timestamp from the original SRT/VTT if available, otherwise "around the Nth sentence").
   - One reuse idea: quote card (max about 15 words on the card), opening line of a post, or a clip start/end suggestion.
6. Never rewrite a quote and still present it as spoken. If you improve the wording, label it "paraphrase" and keep it out of quotation marks.
7. Finish with a short list: the 3 strongest lines and one sentence on why each stands alone.

## Example output

Input (fictional transcript excerpt):

```
Hi everyone, welcome back. Most creators don't fail because of talent, they fail because they stop.
Batch your filming on one day and you will never panic on Sunday night.
Um, it was basically a good week, you know.
```

Script output:

```
1. [score 6] Batch your filming on one day and you will never panic on Sunday night.
   why: contrast, direct advice, one clean clause | sentence #3 in the text
2. [score 5] Most creators don't fail because of talent, they fail because they stop.
   why: contrast, direct advice | sentence #2 in the text
```

Agent follow-up (example):

- Quote: "Most creators don't fail because of talent, they fail because they stop."
- Reuse: quote card, 13 words, plain background, speaker credited.
- Check: the claim is the speaker's opinion, so present it as their view, not as a fact about all creators.

## Limits

- It is a heuristic shortlist, not a judge of quality. A good line can score low and a flat line can score high; human or agent reading is required.
- Sentences are split on punctuation. Transcripts without punctuation (raw auto captions) produce long or odd "sentences"; add punctuation first or raise `--max-words`.
- English-language heuristics (opening words, filler list). Other languages will still be split and ranked by length, but the context and filler checks will not apply.
- It does not map a sentence back to a timestamp; the agent must look it up in the original file.
- Does not check copyright, consent or whether a quote is accurate.

## Testing

```bash
python3 scripts/quote_finder.py --selftest
```

It should print `selftest OK`. It checks that subtitle timestamps are stripped, that lines starting with "This" or containing filler words are skipped, and that duplicated sentences appear once.

Tested on Hermes v1.0.2 on 2026-12-14 (selftest plus a run on a short fictional text file).
