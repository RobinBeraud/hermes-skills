---
name: face-thumbnail
description: Make article and video thumbnails (1200x675) that show the same face every time, in a funny scene, next to a big three-line title. Generates the photo from reference photos, has a vision model reject bad hands, stray text, logos and lookalikes, then lays out the title. Use when a creator, blogger or trainer wants a recognisable thumbnail for each post without a photo shoot.
version: 1.0.0
platforms: [linux, macos, windows]
metadata:
  hermes:
    tags: [thumbnail, image, blog, youtube, wordpress, personal-branding]
    category: media
    requires_toolsets: [terminal]
---

# Face Thumbnail

One thumbnail per article or video, with your face in a scene that tells the subject, a flat bright backdrop and a short title in capitals. The script also works with photos you already have, with no API at all.

![Six thumbnails made with this pipeline](examples/contact-sheet.jpg)

The six examples above come from the blog this skill was written for. Each one lists its title and scene in [examples/README.md](examples/README.md).

## When to use

- "Make the thumbnail for this article."
- "I want my face on every post, like YouTube creators do."
- "Redo the featured images of my blog in one consistent style."
- A publishing job needs an image and must never be blocked by an image service being down.

## Requirements

- Python 3 and Pillow (`pip install pillow`).
- Optional, for the best typography: a Chrome or Chromium binary (set `CHROME_BIN` if it is not on the PATH). Without it the script lays out the title with Pillow.
- Only for `generate`: `curl`, a PhotoGPT API key in `PHOTOGPT_API_KEY`, an OpenAI API key in `OPENAI_API_KEY` for the vision check, and a `config.json` with a few public URLs of reference photos of the person.

## Usage

Copy `config.example.json` to `config.json` and set the brand name, the colours and, for `generate`, the description of the face and the reference photo URLs.

**1. From a photo you already have (no API key):**

```bash
python3 scripts/face_thumbnail.py compose --photo me.jpg \
  --title "Jevons paradox|*feature factory|who wins?" --out thumb.jpg --config config.json
```

Add `--plain-backdrop` when the photo was shot against a flat studio backdrop: the backdrop is extended under the title. Add `--ai` if the photo is AI-generated, to show the badge.

**2. Generated from a scene:**

```bash
python3 scripts/face_thumbnail.py generate --slug jevons-paradox \
  --title "Jevons paradox|*feature factory|who wins?" \
  --scene "he cranks a tiny robot like a pepper mill, eyes bulging as colorful buttons pour out at his feet" \
  --out thumb.jpg --config config.json
```

It prints one JSON line. Read `stage` and report it to the user:

| `stage` | What happened |
|---|---|
| `pro` | Photo generated from the reference photos and accepted by the vision check |
| `model` | The first service failed; a trained face model was used instead (`trained_model_id`) |
| `bank` | Nothing acceptable was generated; a photo from the `photo_bank` folder was used |
| `card` | No photo at all: a drawn card with the title |

`notes` says why each stage was skipped or rejected (for example `pro rejected: hands: six fingers`).

**3. No photo at all:**

```bash
python3 scripts/face_thumbnail.py card --title "Only a title|*and a colour" --out thumb.jpg
```

## How to write the title and the scene

- **Title**: two or three lines separated by `|`, 22 characters or fewer per line, a hook and not the SEO title. The line starting with `*` gets the dark banner. One banner only.
- **Scene**: one sentence in English. A concrete, funny visual metaphor of the subject, with the person as the main actor, one action, one or two props, one facial expression. No brand, no known character or film, no text to display, no named person.
- **Slug**: the same slug always gives the same background colour, so a regenerated thumbnail keeps its look.

## Rules

- An AI photo that the vision model has not checked is never used: if the check is unavailable, the script goes straight to the photo bank or the card.
- Use reference photos only of a person who agreed to it. Do not generate images of someone else's face.
- Keep the AI badge on generated photos that could be mistaken for real ones. Set `ai_badge` to an empty string only when the scene is obviously unreal.
- Generation costs credits on the image service. Tell the user before a batch.

## Limits

- One layout: photo on the right, title on the left, 1200x675.
- `generate` is written for the PhotoGPT API and an OpenAI vision model. Other providers need a new `Context` class; `compose` and `card` have no such dependency.
- The vision check reduces bad images, it does not remove them. Look at the result before publishing anything important.
- Uploading the image to a CMS is not part of this skill.

## Tests

```bash
python3 -m unittest tests.test_face_thumbnail -v   # from the repository root, no network
```
