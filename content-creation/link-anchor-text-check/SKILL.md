---
name: link-anchor-text-check
description: Check the links in a blog post, newsletter or caption draft for vague link text like "click here", broken Markdown links, empty links, repeated or shortened links, and suggest better wording. Use before publishing any text that contains links.
version: 1.0.0
platforms: [linux, macos]
metadata:
  hermes:
    tags: [links, anchor-text, accessibility, seo, blog, newsletter, creators]
    category: content-creation
    requires_toolsets: [terminal]
---

# Link Anchor Text Check

The words you put on a link tell readers (and screen readers, and search engines) where it leads. "Click here" tells them nothing. This skill runs a small local checker on a draft, then the agent rewrites each weak link with wording that describes the destination.

## When to use

- You are about to publish a blog post, newsletter, video description or show notes that contains links.
- A reader told you a link did not work, and you suspect a typo in the Markdown.
- You want your posts to be easier to use with a screen reader.
- You reuse the same wording ("here") for several different links.

## Requirements

- Python 3 (standard library only). No API key, no network access, no link is opened or visited.
- A draft saved as a Markdown, HTML or plain text file.

## Usage

1. Save the draft to a file, for example `/tmp/draft.md`.
2. Run the checker:

```bash
python3 scripts/link_check.py /tmp/draft.md
```

   Options: `--max-density 6` (warn above this many links per 100 words, default 6), `--json` (machine-readable output), `-` as the file name to read from standard input.
3. Read the report. Levels:
   - `[FIX]` something that is broken or unhelpful: vague text ("click here", "read more", "this link"), an empty link, an image link without alt text, a space between `]` and `(` that breaks Markdown, a placeholder destination such as `#`, or the same link text leading to different pages.
   - `[WARN]` worth a look: plain `http://` links, shortened links that hide their destination, very long link text, a raw URL used as the text, the same page linked more than twice, too many links for the text length.
4. For every `[FIX]` and `[WARN]`, the agent proposes a rewrite. Rules for the rewrite:
   - The link text names the destination or the benefit, in 2 to 6 words ("beginner editing guide", not "click here").
   - Put the link on the most informative words, not on a whole sentence.
   - Never change where a link points and never invent a destination. If the target is unknown, ask the user.
   - Keep the author's tone and do not touch text outside the links except to make the link read naturally.
5. Apply the edits to a copy, run the checker again, and repeat until no `[FIX]` remains. Exit code is 1 when any `[FIX]` is printed, otherwise 0.
6. Show the user a short before/after list of the links that changed.

## Example output

Draft (fictional):

```
Want the full guide? [Click here](https://example.com/guide) to read it.
My gear list is [here](https://example.com/gear) and also [here](https://example.org/other).
See [this broken one] (https://example.com/oops) too.
Free preset: [](https://example.com/preset)
Short link: [my template](https://bit.ly/abc123) and [old page](http://example.com/old).
```

Checker output:

```
/tmp/sample_post.md: 7 links, 34 words
[FIX] same link text 'here' leads to 2 different pages
[FIX] line 3: vague link text 'Click here'; say where the link goes
[FIX] line 4: vague link text 'here'; say where the link goes
[FIX] line 4: vague link text 'here'; say where the link goes
[FIX] line 5: space between ] and ( so the link will not work: [this broken one] (https://example.com/oops)
[FIX] line 6: empty link text (https://example.com/preset); screen readers say just 'link'
[WARN] line 7: shortened link hides its destination (bit.ly); readers may not trust it
[WARN] line 7: plain http:// link; check whether an https:// version exists: http://example.com/old
```

Rewrite the agent might propose: "Want the full guide? Read the [complete editing guide](https://example.com/guide)." and "My [gear list](https://example.com/gear) and my [colour grading notes](https://example.org/other) are online."

## Limits

- It judges wording only. It does not open links, so it cannot tell you whether a page exists or has moved.
- The list of vague phrases is English only and short; unusual vague phrases will pass.
- Link density is a rough guide. A resource list can legitimately have many links.
- The HTML support is simple pattern matching, not a full HTML parser. Unusual markup may be missed.
- Links written as reference-style Markdown (`[text][id]`) are not read.
- A broken Markdown link (space between `]` and `(`) is also counted once as a bare URL in the link total.
- Does not check affiliate or sponsored link disclosure; use a dedicated disclosure check for that.

## Testing

```bash
python3 scripts/link_check.py --selftest
```

Prints `SELFTEST OK` when the checker catches every kind of problem in a built-in bad sample and reports nothing on a clean sample. Also verified on a small file with the output shown above.

Tested on Hermes v1.0.2 (2026.9.24) on 2026-12-17.
