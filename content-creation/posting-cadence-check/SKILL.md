---
name: posting-cadence-check
description: Read the publish dates of your posts, videos or newsletters and show your real posting rhythm (silences, empty weeks, weekday spread) so you can compare it with the schedule you think you keep. Use when a creator says "I post regularly" or wants to plan a realistic schedule.
version: 1.0.0
platforms: [linux, macos]
metadata:
  hermes:
    tags: [creators, schedule, consistency, csv, planning]
    category: content-creation
    requires_toolsets: [terminal]
---

# Posting Cadence Check

Most creators feel they post "about weekly". The dates often say something else: a three-week silence, one busy burst, everything on Mondays. This skill reads a list of publish dates and reports the facts, then the agent helps pick a schedule the creator can actually keep.

## When to use

- The user wants to know how consistent their posting really is.
- Before building a content calendar: start from the rhythm that exists, not the one imagined.
- After a break, to see how long the gap was and how to restart gently.
- Do NOT use it to claim that posting more (or on a given day) will raise reach. The script only describes dates, it says nothing about performance.

## Requirements

- Python 3, standard library only. No API key, no network.
- Publish dates, either as a CSV export (YouTube Studio, a newsletter tool, a spreadsheet saved as CSV) with a date column, or a plain text file with one date per line.
- Recognised formats include `2026-03-14`, `14/03/2026`, `14.03.2026`, `Mar 14, 2026`, and ISO timestamps with a time.

## Usage

`SKILL_DIR` is the folder of this skill.

```bash
python3 SKILL_DIR/scripts/cadence.py posts.csv
python3 SKILL_DIR/scripts/cadence.py posts.csv --column "Publish date" --gap-days 10
python3 SKILL_DIR/scripts/cadence.py dates.txt --today 2026-03-20
python3 SKILL_DIR/scripts/cadence.py export.csv --month-first   # 03/04/2026 = March 4
```

Agent workflow:

1. Ask where the dates come from and which platform(s). Mixed platforms: run one file per platform, then compare.
2. Ask the stated goal ("twice a week?"). Write it down before looking at the numbers.
3. Run the script. If the date column is not found it lists the columns: rerun with `--column`. If rows are skipped, tell the user how many.
4. Check the date format: `03/04/2026` is ambiguous. Default is day first; use `--month-first` if the user's export is US style. Confirm with one date the user knows.
5. Report in plain language, in this order: the real rhythm, the gaps, the weekday habit, then the comparison with the stated goal.
6. Propose ONE realistic cadence (a number the user already reached in most weeks), plus a small restart plan if the last post is old. Suggest batching or a buffer of two finished posts. Do not promise results.

## Example output

```
Posts: 6  (from 2026-01-05 to 2026-02-04, 31 days)
Posts on a day that already had one: 1
Average per calendar week: 1.2  (busiest week: 3)
Typical gap between posting days (median): 2.5 days
Longest silence: 23 days (2026-01-07 -> 2026-01-30)
Gaps longer than 7 days: 1
  - 23 days between 2026-01-07 and 2026-01-30
Calendar weeks with zero posts: 2 of 5
  First empty weeks (Monday dates): 2026-01-12, 2026-01-19
By weekday: Mon=2  Tue=0  Wed=3  Thu=0  Fri=1  Sat=0  Sun=0
Days since last post: 6
Rows skipped (no readable date): 1
```

Agent reading of it: "You said weekly. You posted in 3 of 5 weeks, in bursts, then went silent for 23 days. Posting once a week for four weeks in a row would already beat your pattern; here is a restart plan."

## Limits

- Averages hide bursts: always read the gaps and empty weeks, not only the average.
- Weeks start on Monday. Time zones are ignored (only the date part is used).
- Scheduled-but-unpublished items in an export will look like posts; ask the user to remove drafts.
- Describes the past only. It does not know which posts did well, and weekday counts are not advice about the best day.
- Very short histories (under about 8 posts) give weak conclusions: say so.

## Testing

```bash
python3 SKILL_DIR/scripts/cadence.py --selftest   # prints "selftest OK"
```

Also run on a small CSV with a date column and one invalid row; the invalid row is counted as skipped.

Status: tested. Tested on Hermes v1.0.2 on 2026-12-13 (self-test and a sample CSV).
