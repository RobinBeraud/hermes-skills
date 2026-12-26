---
name: number-format-check
description: Scan a draft (post, newsletter, script, caption) for inconsistent number formats such as 1,500 vs 1500, 3.5 vs 3,5, 50% vs 50 percent, $20 vs 20 dollars, 03/04/2026 vs 4 March, 7 pm vs 19:00, then help the author choose one style. Use before publishing any text with figures, prices or dates.
version: 1.0.0
platforms: [linux, macos]
metadata:
  hermes:
    tags: [writing, editing, proofreading, numbers, dates, prices, consistency, newsletter, creators]
    category: content-creation
    requires_toolsets: [terminal]
---

# Number Format Check

Figures are where drafts get sloppy. One paragraph says "12,500 tickets", the next says "8000 shirts". A date reads "03/04/2026" and half your audience thinks it is in March, the other half in April. A price is "$20" in the intro and "30 dollars" in the footer. This skill runs a small local script that lists these mismatches with line numbers, then the agent helps the author pick one style and apply it.

The script reports. It never rewrites your file.

## When to use

- A launch post, price list, event announcement, newsletter or video script with several numbers, prices or dates.
- A text that was assembled from several sources (notes, an AI draft, a partner's copy, an older post).
- Your audience spans countries, so date order and decimal marks matter.
- Last read-through before publishing.

## Requirements

- Python 3 (standard library only). No API key, no network access.
- The draft as a plain text or Markdown file. Front matter, fenced code, inline code, URLs and e-mail addresses are ignored.

## Usage

1. Save the draft, for example `/tmp/draft.md`.
2. Run the check:

```bash
python3 scripts/number_check.py /tmp/draft.md
```

   Options:
   - `--ignore "10k" "2 million"`: snippets to skip (a quote, a product name, a number you write that way on purpose).
   - `--json`: machine-readable output.
   - `-` instead of a file name: read from standard input.
   - Exit code is 0 when nothing is found and 1 when something is flagged.
3. Output: one line per finding, `[kind] line N: forms found, with examples`, then a hint per kind and a `[FIX]` or `[OK]` summary. Kinds:
   - `thousands`: grouping mixed (1,500 / 1.500.000 / 1 500 000 / 1500). Four-digit numbers from 1900 to 2100 are treated as years and skipped.
   - `decimal`: dot and comma decimals both used (3.2 and 4,5).
   - `percent`: 50%, 50 %, 50 percent, 50 per cent mixed.
   - `currency`: for each of USD, EUR and GBP, symbol before, symbol after, code and word forms mixed ($20 and 30 dollars).
   - `date-order`: numeric dates where one is clearly day-first and another month-first.
   - `ambiguous-date`: a numeric date such as 03/04/2026 that can be read both ways.
   - `date-style`: several date styles in one text (2026-04-08, March 5, 7 April, 03/04/2026).
   - `time-style` and `ampm-style`: 12-hour with 24-hour times, and 7 pm / 7pm / 7 p.m. / 7 PM mixed.
   - `abbrev`: 10k / 10K / 10 thousand and 1.2M / 1.2 million mixed.
   - `number-words`: small numbers written both as digits and as words (three and 5).
4. The agent then handles the findings with these rules:
   - Go through one kind at a time. Show the exact lines involved and ask which style the author wants. If the author has no preference, suggest the one that already appears most often and say that is the reason.
   - For dates and decimal marks, ask who the audience is before choosing. Do not switch to another country's convention without asking. For an ambiguous date, never guess the order: ask the author what the real date is, or suggest writing the month as a word.
   - `number-words` is a soft finding. Many guides use digits next to units, prices and percentages and words elsewhere. Say that, and let the author decide.
   - Apply changes to a copy of the file, only on the flagged items. Do not touch numbers inside quotes from other people, and never change a value, only its format.
   - Offer to save the decisions in a small style note ("comma thousands, dot decimals, 5 March 2026, 24-hour times") for the next draft.
5. Run the script again on the corrected copy and report the before/after number of findings and the list of changes made.

## Example output

Fictional draft saved as `/tmp/sample_numbers.md`:

```
[abbrev] line 2: 10k: "10k" (line 2) | 1.2 million: "2 million" (line 2)
[thousands] line 2: comma (1,500): "12,500" (line 2) | plain (1500): "8000" (line 2)
[decimal] line 3: dot (3.5): "3.2" (line 3) | comma (3,5): "4,5" (line 3)
[percent] line 3: 50%: "50%" (line 3) | 50 percent: "12 percent" (line 3)
[ambiguous-date] line 4: "03/04/2026" can be day/month or month/day
[date-order] line 4: day first (25/12/2026): "25/12/2026" (line 4) | month first (12/25/2026): "12/25/2026" (line 4)
[ampm-style] line 5: spaced, lowercase: "7 pm" (line 5) | attached, capitals: "11PM" (line 5)
[time-style] line 5: 12-hour (3 pm): "7 pm" (line 5), "11PM" (line 5) | 24-hour (15:00): "20:30" (line 5)
[currency] line 6: USD - symbol before: "$20" (line 6) | word: "30 dollars" (line 6)
[currency] line 6: EUR - code: "15 EUR" (line 6) | word: "12 euros" (line 6)
...
[FIX] 12 inconsistencies found in /tmp/sample_numbers.md
```

The agent might answer: "Line 2 writes 12,500 with a comma and 8000 without. Which do you prefer? Most of your numbers use commas, so I would change 8000 to 8,000. Line 4 has 03/04/2026: is that 3 April or 4 March? I will not guess."

## Limits

- English-style text only. Month names are English. Other languages and scripts are not read.
- Pattern based, so it can be wrong: a version number such as 17.2 counts as a decimal, a long order number may count as a plain number, and a figure in a title can look like a date. Use `--ignore` for those.
- The word "pounds" is not checked as money (it can be a weight), and only USD, EUR and GBP are covered.
- A 24-hour time is only recognised when the hour is 13 to 23 or has a leading zero, so 10:30 and 12:00 are never counted as 24-hour.
- Numbers with a decimal comma and thousands dots written the European way, for example 1.234,56, are only partly understood.
- The script cannot check that a figure is true or that a date is right. A clean result only means the checked formats do not conflict.

## Testing

```bash
python3 scripts/number_check.py --selftest
```

Prints `SELFTEST OK` when every finding kind is raised on a deliberately messy sample, a clean sample (with front matter, code block, URL, e-mail and inline code containing numbers) gives no finding, `--ignore` removes a finding, line numbers are right, identical formats are not flagged and version or phone-style numbers are left alone. Also run it on the sample above and check exit code 1, and on a clean text to check exit code 0.

Tested on Hermes v1.0.2 (2026.9.24) on 2026-12-26.
