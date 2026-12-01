---
name: voice-consistency-check
description: Compare a new draft (post, caption, newsletter) to your own past writing and flag where the tone drifts, plus any phrases you never want to use. Use before publishing when a draft "doesn't sound like me".
version: 1.0.0
platforms: [linux, macos]
metadata:
  hermes:
    tags: [writing, voice, tone, editing, content-creation]
    category: content-creation
    requires_toolsets: [terminal]
---

# Voice Consistency Check

Builds a simple fingerprint of how you write (sentence length, questions, exclamation marks, emojis, "I" vs "you", hashtags, long sentences) from 3 to 10 of your own past texts, then compares a new draft against it. It also flags a personal "avoid list" of words and phrases.

It measures habits, not quality. A flagged difference is a prompt to look again, not an error.

## When to use

- A draft written with AI help or by a collaborator "doesn't sound like me".
- You want to keep several platforms or several writers consistent.
- You keep a list of words you refuse to use (jargon, hype words) and want a quick scan.

## Requirements

- Python 3 (standard library only). No API key, no network.
- Plain-text files (.txt or .md) of your own past posts, ideally 600+ words in total.

## Usage

1. Ask the user for 3 to 10 of their own past texts and save each as a text file (one per file). Use only texts the user wrote or approved.
2. Build the profile:

```bash
python3 scripts/voice_check.py profile post1.txt post2.txt post3.txt -o voice.json
```

3. Save the new draft to a file and check it. Add the user's avoid list, comma-separated:

```bash
python3 scripts/voice_check.py check draft.txt --profile voice.json --avoid "game-changer,unlock,leverage"
```

4. Read the findings to the user in plain words, e.g. "Your sentences usually run about 7 words, this draft averages 16", then offer a rewrite of only the flagged parts. Keep the user's facts and meaning unchanged.
5. Re-run the check on the rewrite to confirm the drift is gone.

## Example output

```
Draft: 32 words, 16 words/sentence on average
Differences from your usual style:
 - avg_sentence_words: draft 16 vs your usual 6.5 (higher)
 - exclaims_per_100w: draft 9.38 vs your usual 0.0 (higher)
 - emoji_per_100w: draft 6.25 vs your usual 0.0 (higher)
Phrases you wanted to avoid:
 - 'game-changer' x1
 - 'unlock' x1
```

(Output from the built-in sample files; your numbers will differ.)

## Limits

- It counts habits only. It cannot judge humour, accuracy, or whether the draft is good.
- English-oriented: sentence and word detection use Latin letters, so accented words are split imperfectly and non-Latin scripts are not supported.
- Short samples give noisy profiles (the script warns under 600 words).
- Your style varies by platform; build a separate profile per platform if the formats differ a lot.
- The tolerance thresholds are simple rules of thumb, not statistics about audiences or performance.

## Testing

```bash
python3 scripts/voice_check.py --selftest
```

Expected: `selftest OK: ...`. Tested on Hermes (cron run) on 2026-12-01: selftest passed, and profile/check were run on small fictional sample files.
