---
name: unsourced-claim-check
description: Scans a post, script or newsletter draft for statistics, vague authority ("studies show"), absolute words, superlatives and result promises that a reader may want proof for, then helps the creator fix each one. Use before publishing anything that states facts.
version: 1.0.0
platforms: [linux, macos]
metadata:
  hermes:
    tags: [content, fact-check, credibility, editing, writing]
    category: content-creation
    requires_toolsets: [terminal]
---

# Unsourced Claim Check

Finds the sentences in a draft that sound like facts but come with no source, so you can add the source, soften the wording, or cut the sentence. It does not decide what is true. It tells you where a careful reader (or a platform moderator) is likely to ask "says who?".

## When to use

- Before publishing a blog post, newsletter, LinkedIn post, video script or sales page.
- When a draft contains numbers, "studies show", "always/never", "best", or promises of results.
- When you reuse a statistic you remember from somewhere and cannot recall the origin.

## Requirements

- Python 3 (standard library only). No API key, no network.
- The draft saved as a plain text file (or pasted so the agent can save it).

## Usage

1. Save the draft to a file, for example `draft.txt`.
2. Run the checker:

```bash
python3 scripts/claim_check.py draft.txt
python3 scripts/claim_check.py draft.txt --json   # structured output
cat draft.txt | python3 scripts/claim_check.py -  # from stdin
```

3. Agent workflow after the report:
   - For each `statistic` or `study-claim`: ask the creator for the source. If they have none, propose one of three rewrites: (a) remove the number, (b) turn it into a personal observation ("in my last 10 videos..."), (c) mark it "to verify" and do NOT invent a source or a figure.
   - For `absolute` and `superlative`: propose a softer or more precise version, keeping the creator's tone.
   - For `result-promise` and `health-money`: warn that such claims can break advertising rules and platform policies depending on the country, and suggest wording that describes what the creator did or what is typical. This is not legal advice.
   - Never add statistics, quotes or sources that the creator did not supply.
4. Show the creator a before/after list and let them pick; do not rewrite the whole draft silently.

## Example output

Input (fictional):

```
Research shows 9 out of 10 creators quit within a year. My course is the best way to grow, guaranteed.
According to the Example Institute (2023), 30% of people prefer short videos.
```

Output:

```
4 item(s) to review in 3 sentences:

[statistic] sentence 1: "9 out of 10"
  > Research shows 9 out of 10 creators quit within a year.
  Why: Number presented as a fact. Add where it comes from, or say it is your own experience.

[study-claim] sentence 1: "Research shows"
  ...
[absolute] sentence 2: "guaranteed"
[superlative] sentence 2: "best"
```

The sourced sentence (Example Institute) is not flagged.

## Limits

- Pattern matching on English text only; it will miss claims worded in unusual ways and flag some harmless sentences (for example "best friend").
- A sentence counts as "sourced" if it contains a link, "according to", a year in brackets or similar; it does not check that the source exists or says what you claim.
- It cannot verify facts. Verification stays with the creator.
- Not legal or compliance advice.

## Testing

```bash
python3 scripts/claim_check.py --selftest   # prints: selftest OK
```

Status: tested. Tested on Hermes v0.23.6 on 2026-12-08 (selftest plus a fictional sample draft).
