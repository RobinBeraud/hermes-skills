---
name: heading-structure-check
description: Check the headings of a blog post or article draft (Markdown) for skipped levels, several titles, vague or duplicate headings and sections that run too long without a heading, and print the outline. Use before publishing any long text.
version: 1.0.0
platforms: [linux, macos]
metadata:
  hermes:
    tags: [headings, structure, outline, blog, accessibility, seo, creators]
    category: content-creation
    requires_toolsets: [terminal]
---

# Heading Structure Check

Headings are how readers skim, how screen readers jump around and how search engines see the shape of a post. This skill runs a small local script on a draft, prints the outline of the post, flags structural problems, and then the agent proposes clearer headings.

## When to use

- You are about to publish a blog post, newsletter, guide or long caption written in Markdown.
- A post feels like a wall of text and you are not sure where to break it.
- You pasted several drafts together and suspect two titles or repeated sections.
- You want headings that tell a skimmer what each section gives them.

## Requirements

- Python 3 (standard library only). No API key, no network access.
- A draft saved as a Markdown file (`#` style headings, or underlined `===` / `---` style).

## Usage

1. Save the draft to a file, for example `/tmp/draft.md`.
2. Run the checker:

```bash
python3 scripts/heading_check.py /tmp/draft.md
```

   Options: `--max-section-words 300` (warn when this many words sit under one heading), `--max-heading-words 12`, `--json` for machine-readable output, `-` as file name to read from standard input.
3. Read the outline first (each heading with its word count), then the problems:
   - `[FIX]` more than one level-1 heading, a skipped level (H1 straight to H4), an empty heading, or no headings at all.
   - `[WARN]` generic headings ("Overview", "Conclusion", "Misc"), duplicate headings, headings that are too long, end with a full stop or are ALL CAPS, a heading with a single sub-heading below it, a section or an opening that runs past the word limit, or a missing level-1 heading.
4. For each problem the agent proposes a fix. Rules:
   - A heading says what the section gives the reader ("Choose one bag"), not its position ("Part 2" or "Overview").
   - Keep headings under about 8 words and in the author's voice.
   - Fix levels by moving the heading to the right level; never delete content to satisfy the checker.
   - For a long section, suggest where a natural break falls and a heading for it. Do not rewrite the paragraphs.
   - If the site fills in the title itself, ignore the "no level-1 heading" warning.
5. Apply the edits to a copy, run the checker again, and repeat until no `[FIX]` remains. The exit code is 1 when any `[FIX]` is printed, otherwise 0.
6. Show the user the final outline and a short before/after list of renamed headings.

## Example output

Fictional draft saved as `/tmp/sample_post.md`:

```
/tmp/sample_post.md: 7 headings
Outline:
H1 Pack Light for a Week  [0 words, line 1]
H1 Travel Tips  [6 words, line 3]
      H4 Choose one bag  [10 words, line 7]
  H2 Overview  [0 words, line 11]
  H2 Overview  [0 words, line 13]
  H2 WHAT TO DO WHEN IT RAINS ALL DAY.  [0 words, line 15]
    H3 Only child here  [4 words, line 17]
[FIX] line 3: 2 level-1 headings; a post should have one title (second one: 'Travel Tips')
[FIX] line 7: level jumps from H1 to H4 ('Choose one bag'); do not skip a level
[WARN] line 11: generic heading 'Overview'; say what the section gives the reader
[WARN] line 13: generic heading 'Overview'; say what the section gives the reader
[WARN] line 13: duplicate heading 'Overview' (also on line 11)
[WARN] line 15: heading ends with a full stop: 'WHAT TO DO WHEN IT RAINS ALL DAY.'
[WARN] line 15: heading is ALL CAPS, hard to read and sounds shouty: 'WHAT TO DO WHEN IT RAINS ALL DAY.'
[WARN] line 15: 'WHAT TO DO WHEN IT RAINS ALL DAY.' has only one H3 below it; add another or merge it
```

A fix the agent might propose: "Overview" becomes "What fits in one bag", the second "Overview" becomes "Packing for rain", and the ALL CAPS heading becomes "If it rains all day".

## Limits

- It checks structure and wording patterns, not whether a heading is a good one. The agent's suggestions still need the author's judgement.
- Only Markdown is read. Headings written in HTML (`<h2>`) are not detected.
- The list of generic headings is English only and short.
- Word counts ignore code blocks and front matter but count everything else, including list items and quotes.
- Word limits are rough guides; a recipe or a reference page may legitimately have long sections.
- The "single sub-heading" warning is a style rule, not a Markdown error.

## Testing

```bash
python3 scripts/heading_check.py --selftest
```

Prints `SELFTEST OK` when the checker catches each problem type in a built-in bad sample, reports nothing on a clean sample, and ignores front matter and code blocks. Also run on the sample file above, with the output shown.

Tested on Hermes v1.0.2 (2026.9.24) on 2026-12-18.
