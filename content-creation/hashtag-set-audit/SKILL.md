---
name: hashtag-set-audit
description: Audit the hashtags of a social media post or a saved hashtag list (duplicates, singular/plural twins, too many, too long, digits-only, unreadable lowercase strings, placement) and propose a cleaner set. Use before publishing on Instagram, LinkedIn, TikTok, X or similar.
version: 1.0.0
platforms: [linux, macos]
metadata:
  hermes:
    tags: [hashtags, social-media, accessibility, content-creation, audit]
    category: content-creation
    requires_toolsets: [terminal]
---

# Hashtag Set Audit

Checks the hashtags in a draft post and tells you, in plain language, what to fix before you publish. No account, no API key, nothing is sent anywhere.

## When to use

- You paste a draft caption and want a quick check of its hashtags.
- You keep a reusable hashtag list (a "set") and suspect it has repeats or clutter.
- You want hashtags that are readable for people using screen readers.

## Requirements

- Python 3 (standard library only).
- The script: `scripts/hashtag_audit.py` in this skill folder.

## Usage

1. Save the draft in a text file, for example `/tmp/post.txt`.
2. Run the audit (limits are yours to set; the defaults are only a starting point, not a platform rule):

```bash
python3 scripts/hashtag_audit.py /tmp/post.txt --max 5 --max-len 30
python3 scripts/hashtag_audit.py /tmp/post.txt --json      # machine-readable
cat /tmp/post.txt | python3 scripts/hashtag_audit.py -      # from stdin
```

3. Read the findings, then, as the agent, rewrite the hashtag line:
   - Remove exact duplicates (case ignored) and keep one form of singular/plural twins.
   - Cut down to the limit the user gave, keeping the tags that best match the post's topic. Explain which ones were dropped and why.
   - Rewrite long lowercase strings in CamelCase (`#contentcreation` becomes `#ContentCreation`).
   - Move the hashtags to a final line, separate from the sentence.
   - Never invent reach numbers or claim a tag "performs well"; you have no data on that.
4. Show the user the original and the cleaned post side by side.

What the script flags:
- `duplicate`: same tag twice, ignoring capitals.
- `near-duplicate`: a singular/plural pair (`#podcast`, `#podcasts`).
- `too-many`: more distinct tags than your limit.
- `too-long`: a tag longer than the limit.
- `digits-only`: such as `#2024`, which many platforms do not treat as a hashtag.
- `no-camelcase`: long all-lowercase tags that are hard to read.
- `placement`: hashtags scattered in the text instead of grouped at the end.

## Example output

```
Hashtags found: 7 (distinct: 6)
[WARN] duplicate: #Marketing used 2 times; keep one.
[INFO] near-duplicate: Singular/plural twins: #podcast, #podcasts. Pick one.
[WARN] too-many: 6 distinct hashtags, your limit is 5.
[WARN] digits-only: #2024 is only digits; many platforms do not treat it as a hashtag.
[WARN] too-long: #thisisaverylonghashtagwithoutcamelcase is 38 characters (limit 30).
[INFO] no-camelcase: #thisisaverylonghashtagwithoutcamelcase is long and all lowercase. ...
```

## Limits

- It checks form, not relevance or reach: it cannot tell whether a hashtag is popular, banned or misleading on a platform.
- Platform rules change; the limits are parameters you choose, not official values.
- The singular/plural check is a simple English-style rule; other languages may be missed or mis-matched.
- CamelCase detection only flags long all-letter lowercase tags; it cannot split words for you (the agent does that).
- Hashtags inside URLs or HTML entities are ignored on purpose.

## Testing

```bash
python3 scripts/hashtag_audit.py --selftest    # prints: selftest OK
```

Tested on Hermes v0.23.6 on 2026-12-06 (self-test and a sample post, both passed).
