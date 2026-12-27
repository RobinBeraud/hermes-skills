---
name: duplicate-topic-check
description: Compare a list of new content ideas against your past post, video or newsletter titles and flag ideas that repeat something you already published or repeat each other. Use when planning a calendar, before writing a post, or when brainstorming with an assistant that does not know your archive.
version: 1.0.0
platforms: [linux, macos]
metadata:
  hermes:
    tags: [content-planning, ideas, editorial-calendar, archive, duplicates, creators, blog, newsletter]
    category: content-creation
    requires_toolsets: [terminal]
---

# Duplicate Topic Check

Brainstorming tools, assistants and tired brains all suggest the same topics again. After a year of posting, you cannot remember every title you used. This skill compares a list of new ideas with the titles you already published and shows which ideas are too close to old ones, and which ideas in the new list repeat each other. The agent then helps you decide: drop, merge, or give the idea a clearly different angle.

The script only reports. It never edits your files.

## When to use

- You have a batch of ideas (from a brainstorm, an assistant, audience questions) and want to know which are really new.
- You plan a month of content and want to avoid repeating yourself by accident.
- You want to know if an old post could be updated and re-shared instead of writing a new one.
- You inherit a channel or blog and need a quick view of what is already covered.

## Requirements

- Python 3 (standard library only). No API key, no network.
- Two lists in plain text (one title per line, bullets or numbers are fine) or CSV (a column named `title`, `titre`, `idea` or `name`, otherwise the first column). A CSV export of your posts or videos works; only the title column is read.

## Usage

1. Save your past titles, for example `/tmp/past.txt`, and the new ideas, for example `/tmp/ideas.txt`. If the user has no list of past titles, ask for an export or a pasted list. Do not make titles up.
2. Run:

```bash
python3 scripts/topic_overlap.py /tmp/past.txt /tmp/ideas.txt
```

   Options:
   - `--threshold 0.4`: lower finds more (looser) matches, higher keeps only near copies. Default 0.55.
   - `--past-column` and `--ideas-column`: pick the CSV column.
   - `--json`: machine-readable output. `-` as the past file reads standard input.
   - Exit code 0 when nothing overlaps, 1 when something is flagged.
3. Read the output. Each line has a label (`related`, `close`, `very close`), a score from 0 to 1, the two titles and the shared words (word endings are trimmed, so "grow" and "growing" match).
4. The agent then follows these rules:
   - Show each flagged pair side by side and propose one option per pair: skip the idea, update the old post, or keep the idea with a new angle (name the angle, for example a different audience, format or time frame).
   - Do not claim two titles cover the same ground just because the score is high. The score compares words only. If unsure, ask the author or check the content of the old post.
   - For `duplicate ideas` pairs, suggest keeping the stronger one or merging them into one piece.
   - Finish with the list of ideas that are clear, and offer to run the check again on revised ideas.

## Example output

Fictional lists:

```
Checked 6 idea(s) against 4 past title(s), threshold 0.55
[very close 1.0] "Growing a newsletter list: how to"  ~  past: "How to grow your newsletter list"  (shared: grow, list, newsletter)
[very close 1.0] "Beginner camera tips"  ~  past: "10 camera tips for beginners"  (shared: beginner, camera, tip)
[very close 0.88] "Grow newsletter lists fast"  ~  past: "How to grow your newsletter list"  (shared: grow, list, newsletter)
[duplicate ideas 0.88] "Growing a newsletter list: how to"  ~  "Grow newsletter lists fast"  (shared: grow, list, newsletter)
Clear of past titles: 2 of 6
[REVIEW] 4 overlap(s) with past titles, 1 duplicate pair(s) among ideas
```

The agent might say: "Two ideas repeat your older newsletter-growth post. Instead of a new post, you could update the old one. 'My morning coffee routine' is new for your archive."

## Limits

- It compares words, not meaning. "Why I quit posting every day" and "Why I stopped posting daily" can be missed because the words differ. The reverse also happens: two titles with the same words can be about different things.
- English only. Word-ending trimming is simple and sometimes cuts a word oddly (for example "evening" becomes "even" in the shared list); matching still works.
- It compares titles only, not the body of posts.
- Very short titles (one or two meaningful words) can give high scores by chance.
- A clean result does not prove an idea is original, only that no similar title appears in the list you gave.

## Testing

```bash
python3 scripts/topic_overlap.py --selftest
```

Prints `SELFTEST OK` when a reworded idea matches its original, an unrelated idea is not flagged, duplicate ideas are paired, plural and verb endings are matched, CSV and bullet lists are read correctly and an empty past list gives no result. Also run it on the example above (exit code 1) and on two unrelated lists (exit code 0).

Tested on Hermes v1.0.2 (2026.9.24) on 2026-12-27.
