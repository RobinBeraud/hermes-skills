---
name: alt-text-audit
description: Finds images with missing or poor alt text in Markdown or HTML posts, then writes clear, useful alt text for each one. Use before publishing a blog post, newsletter page or website copy.
version: 1.0.0
platforms: [linux, macos]
metadata:
  hermes:
    tags: [accessibility, alt-text, blog, images, seo, content]
    category: content-creation
    requires_toolsets: [terminal]
---

# Alt Text Audit

Alt text is the short description of an image that screen readers read aloud. It also shows when an image fails to load, and search engines use it. Most creators leave it empty or leave the camera file name. This skill finds those images and helps you write better descriptions.

## When to use

- You finished a blog post, landing page or newsletter archive page and want to check images before publishing.
- You have a folder of Markdown or HTML files and want to know which images have no usable alt text.
- You want alt text written for a list of images, based on what you tell the agent about them.

## Requirements

- Python 3 (standard library only). No API key, no network.
- Files in Markdown (`.md`, `.markdown`) or HTML (`.html`, `.htm`).

## Usage

1. Run the audit on a file or a folder:

```bash
python3 scripts/alt_audit.py path/to/post.md
python3 scripts/alt_audit.py path/to/site-folder --json
python3 scripts/alt_audit.py post.md --max-len 100
```

The script exits with 0 when everything is fine, 1 when something needs attention.

2. What it flags:
   - missing alt attribute, or empty alt (empty is fine only for purely decorative images)
   - alt text that is a file name (for example `IMG_2041.jpg`) or a generic word like "image" or "logo"
   - alt text starting with "image of" or "photo of" (the screen reader already announces an image)
   - alt text longer than the limit (default 125 characters)
   - very short alt text
   - the same alt text reused for different images

3. Agent instructions after the audit. For each flagged image:
   - Ask the user what the image shows if the file name and surrounding text do not make it clear. Never guess details you cannot see: if you have no image description, ask.
   - Write one sentence that says what matters about the image in the context of the page. Say what a reader would miss without it.
   - Keep it under about 125 characters, no "image of", no keyword stuffing.
   - If the image contains text (a quote card, a screenshot of settings), include the important words.
   - Charts: state the main takeaway, and put the full data in the page text.
   - Decorative images (dividers, background flourishes): propose an empty alt (`alt=""`), and say why.
   - Logos that link somewhere: describe the destination, not the logo.
4. Show proposals as a short list (file, line, current alt, proposed alt) and apply changes only if the user asks. Re-run the script to confirm it passes.

## Example output

```
Images found: 5 | Needing attention: 4
post.md:2  src=hero.png  alt=''
    - empty alt (fine only if the image is purely decorative)
post.md:3  src=desk.jpg  alt='IMG_2041.jpg'
    - looks like a file name
post.md:4  src=laptop.jpg  alt='Photo of a laptop'
    - starts with 'image of / photo of', screen readers already say it is an image
post.md:6  src=logo.png  alt=None
    - missing alt attribute
```

Proposed fix for line 4: `Laptop open on a desk showing a half-written newsletter draft` (only if that is what the image shows).

## Limits

- The script reads text only. It cannot look at the image, so it cannot tell whether an alt text is accurate, only whether it is missing or looks weak.
- Images added by CSS backgrounds, page builders or JavaScript are not seen. Markdown reference-style images (`![alt][ref]`) are not detected.
- Rules are simple heuristics and can produce false alarms (for example a short but valid alt such as "Map").
- This is a writing aid, not a full accessibility audit.

## Testing

```bash
python3 scripts/alt_audit.py --selftest
```

Expected: `selftest OK`. Also run on a small Markdown file with a mix of good and bad images and compare to the Example output above.

Tested on Hermes v0.23.1 on 2026-11-29 (self-test and a sample Markdown file, Markdown input only; HTML input covered by the self-test).
