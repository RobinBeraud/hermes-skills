---
name: talk-time-balance
description: Measure who talks how much in a labelled interview, podcast or webinar transcript (word share, turns, questions, longest monologue) and flag an unbalanced conversation. Use after recording, before publishing or when preparing the next episode.
version: 1.0.0
platforms: [linux, macos]
metadata:
  hermes:
    tags: [podcast, interview, transcript, webinar, content-creation]
    category: content-creation
    requires_toolsets: [terminal]
---

# Talk-Time Balance

Hosts often feel they "let the guest speak", but the transcript can say otherwise. This skill counts, per speaker, how many words they said, how many turns they took, how many questions they asked and how long their longest uninterrupted turn was. It then explains the result in plain words.

It measures words, not minutes, and it says nothing about whether the content is good. It is a mirror, not a judge.

## When to use

- You just recorded an interview, podcast, live session or webinar and want to know if you talked too much.
- You want to hold yourself to a personal target (for example "the guest gets at least 60% of the words").
- You compare several episodes to see whether your habits change.

## Requirements

- Python 3 (standard library only). No API key, no network.
- A transcript where speakers are labelled, in one of two forms:
  - Text lines such as `Alice: Welcome to the show.` (optional timestamps in front, like `[00:01:05] Alice: ...`).
  - A WebVTT subtitle file using voice tags such as `<v Alice>Welcome</v>`.
- Plain subtitle files without speaker names cannot be used: ask the user to add the names first (or use a transcription tool that separates speakers).

## Usage

1. Ask the user for the transcript file and, if they have one, the host's name and a personal target.
2. Run the analysis (the script is in this skill's `scripts/` folder):

```bash
python3 scripts/talk_time.py episode.txt --host Alice --max-host-share 40 --min-guest-share 60
```

   Options: `--host NAME`, `--max-host-share PERCENT`, `--min-guest-share PERCENT`, `--min-turns N` (a label must appear N times to count as a speaker, default 2, which prevents lines like `Note: ...` from becoming a fake speaker), `--json` for machine-readable output.
3. Explain the table to the user in everyday language: "You spoke about a quarter of the words, your guest about three quarters. Your longest turn was 15 words."
4. If a limit is exceeded, point to concrete places: ask which turns are the longest (the JSON output gives the turn number) and suggest cutting or shortening them in the next recording, never in this transcript without the user's consent.
5. Do not draw conclusions about the guest's quality or about audience reaction from these numbers.

## Example output

```
Total: 97 words, 7 turns, 2 speakers

Speaker              Words   Share  Turns  Avg/turn Questions  Longest
Bob                     71   73.2%      3      23.7         0       42
Alice                   26   26.8%      4       6.5         2       15

Notes:
- Alice speaks 26.8% of the words, within your limit of 40%.
- Guests together get 73.2%, meeting your target of 70%.
(Share is by word count, not by time. Words are only a proxy: fast and slow speakers differ.)
```

(The numbers come from a tiny made-up sample; real episodes are much longer.)

## Limits

- Word counts, not seconds: it ignores pauses, speed and laughter.
- Speaker names must be written consistently (`Alice` and `Alice B.` count as two people).
- Only 2 or more appearances make a label a speaker (adjust with `--min-turns`); a guest who speaks exactly once is merged into the previous speaker unless you pass `--min-turns 1`.
- Questions are counted by question marks, so transcripts without punctuation will show zero.
- Short reactions ("Right.", "Yes.") are counted as turns, which lowers average turn length.
- Tested on made-up samples only (plain text with and without timestamps, WebVTT). Real transcripts from a given transcription tool may use other label styles.

## Testing

```bash
python3 scripts/talk_time.py --selftest
```

Expected: `selftest OK`. The self-test covers label parsing, merging consecutive lines, timestamps, WebVTT voice tags, share calculation and the host limit message.

Tested on Hermes v1.0.2 on 2026-12-19 (self-test and a run on a made-up sample transcript).
