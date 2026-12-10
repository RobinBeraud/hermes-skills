---
name: audience-question-miner
description: Finds the questions your audience keeps asking in comments, DMs or survey answers, groups them into themes, and turns the biggest themes into content ideas. Use when you wonder what to make next and your inbox already holds the answer.
version: 1.0.0
platforms: [linux, macos]
metadata:
  hermes:
    tags: [audience, comments, content-ideas, research, faq]
    category: content-creation
    requires_toolsets: [terminal]
---

# Audience Question Miner

Your comments are a free list of what people want to know. The trouble is that the same question comes back in ten different wordings, buried between compliments. This skill pulls out only the questions, groups the similar ones, and ranks the themes so you can see which topic deserves its own video, post or FAQ.

## When to use

- You are stuck on what to publish next.
- You answer the same question again and again in comments or DMs.
- You want an FAQ, a pinned comment, a highlight or a lead magnet based on real demand.
- You ran a survey or a Q&A sticker and have a pile of free-text answers.

## Requirements

- Python 3 (standard library only). No API key, no network, nothing leaves your machine.
- Your comments exported or pasted into a file:
  - `.txt`: one comment per line, or
  - `.csv`: with a column holding the text (auto-detected if named `comment`, `text`, `message`, `body`, `content` or `reply`, otherwise pass `--column`).
- English text works best. The question detection looks for a question mark or an English question opener (how, what, why, can, do...). Other languages are only partly detected.

## Usage

1. Ask the user for their comments file. If they only have the text, save it to a scratch file, one comment per line. Never ask for passwords or account access: an export or a copy-paste is enough.
2. Run the script from the skill folder:

```bash
python3 scripts/question_miner.py comments.csv
python3 scripts/question_miner.py comments.csv --column message --min-group 3
python3 scripts/question_miner.py week1.txt week2.txt --top 15
python3 scripts/question_miner.py comments.txt --json
```

Options: `--column` (CSV column name), `--min-group` (smallest theme shown, default 2), `--top` (number of themes, default 10), `--threshold` (how similar questions must be to merge, default 0.4; lower merges more), `--json`.

3. Read the themes. For each one, check the real examples: the keywords are only a hint, and the grouping is approximate.
4. Report in plain language:
   - The 3 to 5 biggest themes, with the exact count the script printed and one real example question each.
   - For each theme, a concrete content idea (a video title, a post angle, an FAQ entry) written for this creator's tone.
   - Questions that were merged wrongly or split apart, so the user can see what the tool missed.
   - Do not name or quote commenters. Do not invent counts, and do not say "most of your audience" from a small sample.
5. Offer to draft the first piece (for example a short answer post for the top theme) and a pinned-comment reply.

## Example output

Sample run on a made-up file of 10 comments (`--selftest` prints this):

```
Comments read: 10
Questions found: 10 (100% of comments contain one)

1. [3 questions] keywords: camera, video, film
     - "What camera do you use for these videos?"
     - "which camera are you filming with?"
     - "Which camera is that?"
2. [3 questions] keywords: edit, video, fast
     - "How do you edit your videos so fast?"
     - "What app do you use to edit?"
     - "How long does it take you to edit one video?"
3. [2 questions] keywords: coach, offer, includ
     - "Do you offer coaching?"
     - "How much is your coaching and what is included?"

2 one-off question(s) not shown (use --min-group 1 to list them).
```

Possible follow-up from the agent: "Camera questions came up 3 times: a short 'my filming setup' video would answer them. Editing came up 3 times: consider a behind-the-scenes edit."

## Limits

- Grouping is keyword overlap, not understanding. Two questions about the same thing in very different words can end up in separate themes; unrelated questions that share a word can merge. Always read the examples.
- Keywords are lightly shortened (for example "included" shows as "includ"). That is cosmetic.
- Statements that imply a question ("I wish I knew the price") are not detected.
- Non-English comments are mostly missed. Emoji-only and very short comments are ignored.
- Counts describe the file you provide, not your whole audience.

## Testing

```bash
python3 scripts/question_miner.py --selftest
```

It checks question extraction and grouping on a built-in sample and prints `selftest OK`. A CSV run with a `comment` column, `--json` output and the missing-column error were also checked by hand on made-up data.

Tested on Hermes v0.23.6 on 2026-12-10.
