---
name: capitalization-consistency-check
description: Check a blog post, newsletter or script draft for inconsistent capitalization (Title Case mixed with sentence case in headings, a brand name written several ways, a lowercase "i", sentences starting in lowercase, bullet lists with mixed starts), then help the author fix them. Use before publishing any text.
version: 1.0.0
platforms: [linux, macos]
metadata:
  hermes:
    tags: [writing, style, editing, proofreading, blog, newsletter, creators, capitalization]
    category: content-creation
    requires_toolsets: [terminal]
---

# Capitalization Consistency Check

Small capitalization slips are the ones readers notice first and authors miss last: one heading says "How To Grow Your Channel" while the next says "Why consistency matters", a brand appears as "YouTube" in one paragraph and "Youtube" in another, a bullet list starts half in capitals and half not. None of it is a spelling mistake, so a normal spell checker stays silent.

This skill runs a small local script on a draft and lists every place where the capitalization disagrees with itself. The agent then helps the author pick one style and apply it.

## When to use

- You are about to publish a post, newsletter, video description or script.
- A draft was written over several days or pasted together from several sources.
- You used a phone keyboard or dictation and suspect stray lowercase sentence starts.
- You want headings and lists to look like one person wrote them.

## Requirements

- Python 3 (standard library only). No API key, no network access.
- The draft as a plain text or Markdown file. Front matter, fenced code, inline code, link targets, block quotes (lines starting with `>`) and text inside double quotes are ignored.

## Usage

1. Save the draft, for example `/tmp/draft.md`.
2. Run the check:

```bash
python3 scripts/cap_check.py /tmp/draft.md
```

   Options: `--json` for machine-readable output, `-` instead of a file name to read standard input. The exit code is 1 when something is flagged, 0 otherwise.
3. The output is a summary line and one line per finding:
   - `[HEADINGS]` headings with at least two words after the first one are classified as Title Case (every main word capitalized) or sentence case (no main word capitalized). Both styles in one draft are flagged. Headings that mix (a single proper name in a sentence-case heading, for instance) are left alone.
   - `[VARIANT]` the same word written with different capitals in the middle of sentences (for example YouTube, Youtube and youtube), with counts and the first line of each form.
   - `[PRONOUN]` a lowercase "i" used as "I", including i'm, i'll and i've.
   - `[LOWERCASE]` a paragraph or sentence that starts with a lowercase word.
   - `[LIST]` a list of three or more items where some start with a capital and others with a lowercase letter.
4. The agent then follows these rules:
   - Ask the author which heading style they prefer (Title Case or sentence case). If there is no answer, use sentence case, which is the more common choice for blog posts, and say so.
   - For `[VARIANT]`, never guess the official spelling of a brand or product. Use the spelling the author confirms, or the one on the brand's own website if the agent can check it. Words that are legitimately both (for example a company name and a common word) should be left alone and reported as such.
   - Fix `[PRONOUN]` and `[LOWERCASE]` only when they are clearly typos. Leave deliberate stylistic lowercase (a poem, a quoted handle, a product name such as eBay).
   - For `[LIST]`, make all items follow the style the majority already uses.
   - Edit a copy and change only the flagged places. Never change wording, meaning or facts.
   - Run the script again and show the before and after.

## Example output

Fictional draft saved as `/tmp/sample_caps.md`:

```
/tmp/sample_caps.md: 31 words | FLAGGED
[HEADINGS] 1 in Title Case, 1 in sentence case. Title Case: line 1 "How To Grow Your Channel Fast" | sentence case: line 3 "Why consistency matters more"
[VARIANT] "youtube" written as YouTube (1x, first on line 5), Youtube (1x, first on line 5), youtube (1x, first on line 5)
[PRONOUN] line 5: i think so.
[LOWERCASE] line 7: we start today.
[LOWERCASE] line 7: and then?
[LIST] list starting on line 9: 2 items start with a capital, 1 with a lowercase letter
[FIX] Pick one style per draft and apply it everywhere. Brand names may have one official spelling: confirm it with the author before changing.
```

A consistent draft prints a single line ending in `| ok`.

## Limits

- It checks consistency, not correctness. It does not know the official spelling of any brand, and it does not check grammar or spelling.
- Heading classification is a rule of thumb: short headings (fewer than two main words after the first) and headings with proper names are skipped.
- `[VARIANT]` ignores words at the start of a sentence, after a colon and short words (under three letters), but it can still flag a word that is legitimately both a name and a common noun.
- A sentence split on an abbreviation can produce a false `[LOWERCASE]`; only a few common abbreviations (e.g., i.e., etc., vs., Dr., Mr.) are recognized.
- Tuned for English. Other languages have different capitalization rules (for example German nouns).

## Testing

```bash
python3 scripts/cap_check.py --selftest
```

Prints `SELFTEST OK` when the script catches mixed heading styles, brand variants, a lowercase "i", lowercase sentence starts and mixed lists, stays quiet on a consistent draft, and ignores code, quotes, links and block quotes. Also run it on the sample file above.

Tested on Hermes v1.0.2 (2026.9.24) on 2027-01-02.
