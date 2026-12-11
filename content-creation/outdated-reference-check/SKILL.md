---
name: outdated-reference-check
description: Scans old blog posts, newsletters or scripts for wording that has gone stale (old years, "this month", "coming soon", prices, version numbers) and proposes evergreen rewrites. Use before re-promoting or republishing older content.
version: 1.0.0
platforms: [linux, macos]
metadata:
  hermes:
    tags: [content, evergreen, editing, republishing, audit]
    category: content-creation
    requires_toolsets: [terminal]
---

# Outdated Reference Check

Old posts quietly go stale: "this year" now means last year, "coming soon" never came, the price changed. This skill finds those spots so you can fix them before you share the post again.

## When to use
- You are about to re-share, update or republish an older post, newsletter or video script.
- You want a quick audit of a folder of past articles to decide which ones need a refresh.
- Someone points out that a piece "feels dated".

## Requirements
- Python 3 (standard library only). No API key, no internet.
- Your content as plain text files: `.md`, `.txt` or `.html`. Copy and paste into a `.txt` file if it lives elsewhere.

## Usage
1. Put the posts in a folder, for example `~/posts/`.
2. Run the scanner (the reference year defaults to the current year):

```bash
python3 scripts/outdated_refs.py ~/posts/
python3 scripts/outdated_refs.py ~/posts/my-post.md --year 2026
python3 scripts/outdated_refs.py ~/posts/ --json
```

3. The scanner flags five kinds of wording: `old-year`, `future-year`, `relative-time` ("last month", "currently", "coming soon", "recently"), `version` (v2.3.1) and `price` ($19, 10 EUR).
4. Then the agent does the judgment part, which a script cannot do:
   - For each flag, decide: still true, outdated, or unknown. Never guess a current price, version or date: mark it "needs checking by the author" instead.
   - Propose an evergreen rewrite when possible ("this year" becomes the explicit year only if the author confirms it, or the phrase is simply removed).
   - Group the files by urgency: most flags first, but put anything with a price or a promise ("coming soon") above plain years.
   - Never edit the original files. Write the suggestions in a separate review file.

## Example output
```
== posts/best-tools.md (5 flags)
  line   1 [old-year] "2021" -> Best tools in 2021
  line   2 [relative-time] "just launched" -> We just launched v1.2 and it is free right now.
  line   2 [version] "v1.2" -> We just launched v1.2 and it is free right now.

Scanned 1 file(s); 5 flag(s). Reference year: 2026.
```
Agent review for line 2: "Time-sensitive claim (launch, version, free). Check whether v1.2 is still the current version and whether it is still free. Suggested wording once verified: 'Version 1.2 is free (checked on <date>).'"

## Limits
- It matches words and patterns, not meaning. A flag such as "today" or "new" can be harmless, and a stale fact written without any of these words will be missed.
- Years in quotes, historical dates and book titles are flagged too; ignore those.
- It does not check the real world: whether a price or version is still correct must be verified by a human or another source.
- English wording only.

## Testing
```bash
python3 scripts/outdated_refs.py --selftest   # prints: selftest OK
```
Tested on Hermes (CLI, Python 3) on 2026-12-11: selftest passed, and a sample file with an old year, a version and relative-time wording was flagged as expected. Agent-side rewrite suggestions were not tested on real posts.
