---
name: filler-word-check
description: Counts filler words ("um", "you know", "basically") and repeated phrases in a video or podcast transcript, then suggests which lines to re-record or trim. Use before editing a talking-head video, podcast or voice-over.
version: 1.0.0
platforms: [linux, macos]
metadata:
  hermes:
    tags: [transcript, video, podcast, editing, speaking, content-creation]
    category: content-creation
    requires_toolsets: [terminal]
---

# Filler Word Check

Reads a transcript (plain text, .srt or .vtt) and tells you how many filler words you used, which ones, how often per minute, which phrases you keep repeating, and which lines are the densest. The agent then turns the numbers into practical editing advice.

## When to use

- You recorded a video, podcast or voice-over and want to know where to cut or re-record.
- You want to track whether your speaking is getting cleaner from one episode to the next.
- You have a caption file exported from your editor or a transcription tool and want a quick quality pass.

## Requirements

- Python 3 (standard library only). No API key, no network.
- A transcript file in English (.txt, .srt or .vtt). The default filler list is English; add your own words with `--extra` for other languages.

## Usage

1. Ask the user for the transcript file path (or save pasted text to a `.txt` file in a temp folder).
2. Run the script:

```bash
python3 scripts/filler_check.py transcript.srt
python3 scripts/filler_check.py transcript.txt --words 150     # plain text: assume 150 words/min
python3 scripts/filler_check.py transcript.vtt --extra "right,so yeah"
python3 scripts/filler_check.py transcript.srt --only "um,uh,you know" --json
```

3. Read the result and answer in plain language:
   - Give the headline: filler hits, percentage of words, fillers per minute (only if timestamps or `--words` were given).
   - Words listed under "Check context" (like, right, actually, literally, honestly, anyway) are sometimes real words. Tell the user these counts may be overstated and look at the dense lines before judging.
   - Point at the 3 densest lines with their timestamps as candidates to re-record or trim.
   - Name repeated phrases and suggest one alternative or simply cutting them.
   - Offer one habit tip for the next recording, such as pausing silently instead of saying "um". Do not claim any "ideal" rate as a fact: say that it depends on style and audience.
4. Never rewrite the user's transcript unless asked.

## Example output

```
Words: 24 | Filler hits: 8 (33.3% of words)
About 40.0 fillers per minute over 0.2 min
Counts: um x2, basically x2, uh x1, like x1, you know x1, actually x1
Check context (not always fillers): actually, like
Dense line 00:05: Basically it is, like, uh, actually really simple and um basically fast.
Dense line 00:00: So um today we are going to talk about, you know, editing.
```

(Output from the built-in sample; it is a tiny, made-up example.)

## Limits

- Matching is by plain words, so it cannot tell "like" as a filler from "like" as a verb. That is why ambiguous words are flagged.
- The result depends on the transcription tool: many tools silently remove "um" and "uh", which makes the counts too low. Mention this to the user if the counts look suspiciously small.
- English default list only; no language detection.
- Per-minute rate uses the last cue end time, so long silences at the end skew it. For plain text it relies on the pace you pass with `--words`.
- Does not analyse audio (pauses, tone); only text.

## Testing

```bash
python3 scripts/filler_check.py --selftest     # prints "selftest OK"
```

Status: tested. Tested on Hermes (cron environment) on 2026-12-05 with the built-in selftest plus one small .srt and one .txt sample.
