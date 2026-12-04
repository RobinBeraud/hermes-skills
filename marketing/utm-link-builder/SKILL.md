---
name: utm-link-builder
description: Builds consistently tagged UTM tracking links for social posts, newsletters and bio links, and audits existing links for spelling drift; use before sharing links so analytics can tell your channels apart.
version: 1.0.0
platforms: [linux, macos]
metadata:
  hermes:
    tags: [utm, links, analytics, tracking, creators, marketing]
    category: marketing
    requires_toolsets: [terminal]
---

# UTM Link Builder

Tag every link you share (Instagram bio, newsletter, YouTube description, partner post) so your analytics shows which channel and campaign brought each visit, without "Instagram", "instagram" and "ig" showing up as three separate sources.

## When to use

- You are about to publish a campaign and want one tagged link per channel.
- Your analytics report has the same source spelled several ways.
- You have a spreadsheet of links and want them all tagged the same way.

## Requirements

- Python 3 (standard library only). No API key, no network access.
- A CSV with columns `url, source, medium, campaign` (optional `content`, `term`), or a text file of already-tagged links.

## Usage

Naming rules the agent applies: lowercase, spaces and underscores become hyphens, odd characters dropped. Existing query parameters and `#anchors` are kept. `source`, `medium` and `campaign` are required; `content` (which button or placement) and `term` are optional.

1. Ask the user for the destination page, the channels, and the campaign name. Suggest simple, stable names: source = where the link lives (`instagram`, `newsletter`), medium = type (`social`, `email`, `video`), campaign = the launch or theme.
2. Write the rows to a CSV, then run:

```bash
python3 scripts/utm_links.py build links.csv -o tagged.csv
```

The output has `line, tagged_url, notes`. Rows that cannot be built have an empty `tagged_url` and a reason in `notes` (missing field, not a web address). Duplicates and replaced `utm_` parameters are flagged.

3. To check links that already exist (pasted from posts, a doc or a spreadsheet export):

```bash
python3 scripts/utm_links.py audit existing_links.txt
```

It reports untagged links, missing required parameters, capital letters, and values that differ only by case, hyphen or underscore.

4. Give the user the tagged links grouped by channel, plus a short list of the naming choices made so they can reuse them next time.

## Example output

```
3 links checked
- no utm parameters: https://example.com/b
- utm_source spelled several ways (analytics will split them): Instagram, instagram
- utm_source has capital letters: Instagram
```

Build output (CSV):

```
2,https://example.com/course?utm_source=instagram&utm_medium=social&utm_campaign=spring-launch&utm_content=bio-link,
5,,missing medium
```

## Limits

- It cannot know that `ig` and `instagram` mean the same thing, only that spellings differ by case, hyphen or underscore. Pick one name per channel yourself.
- It does not shorten links, check that pages load, or read your analytics.
- Do not put personal data (names, emails) in UTM values: they are visible in the link.
- Some platforms strip or rewrite parameters; test one link per platform.
- Tagging your own links is fine, but sponsored or affiliate posts still need a clear disclosure.

## Testing

```bash
python3 scripts/utm_links.py --selftest
```

Expected: `selftest OK`. Also run `build` and `audit` on the example files above.

Tested on Hermes (local run of selftest, build and audit on fictional example.com data) on 2026-12-04.
