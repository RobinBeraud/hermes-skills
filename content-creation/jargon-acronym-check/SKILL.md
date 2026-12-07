---
name: jargon-acronym-check
description: Finds acronyms that are never explained, acronyms used before their definition, and stock buzzwords in a draft (post, newsletter, script, pitch), then suggests plain-language fixes. Use before publishing to a general audience.
version: 1.0.0
platforms: [linux, macos]
metadata:
  hermes:
    tags: [writing, plain-language, editing, jargon, content-creation]
    category: content-creation
    requires_toolsets: [terminal]
---

# Jargon and Acronym Check

Scans a draft for the things that quietly lose readers: acronyms nobody explained (CTA, ROI, KPI...), acronyms used before they were spelled out, and stock buzzwords ("leverage", "seamless", "circle back"). The agent then proposes plain-language rewrites, keeping the author's voice.

## When to use

- You are about to publish a post, newsletter, video script, bio or pitch and want to know where a newcomer would get lost.
- You write for a mixed audience and want to decide which acronyms deserve a one-time explanation.
- You want a quick buzzword sweep on a sponsored brief or client deliverable.

## Requirements

- Python 3 (standard library only). No API key, no network.
- A draft as a text or Markdown file (or pasted text saved to a temporary `.txt` file).

## Usage

1. Get the draft file path from the user. If they pasted text, save it to a temp file first.
2. Ask (or infer) which acronyms the audience already knows, for example `SEO` for a marketing audience.
3. Run:

```bash
python3 scripts/jargon_check.py draft.txt
python3 scripts/jargon_check.py draft.txt --known "SEO,CTA"
python3 scripts/jargon_check.py draft.txt --json
cat draft.txt | python3 scripts/jargon_check.py -
```

4. Turn the report into advice:
   - **Undefined acronyms**: for each, offer either a spelled-out first use ("call to action (CTA)") or a plain replacement ("button text"). If it appears only once, prefer the plain words and drop the acronym.
   - **Used before being explained**: point to the first line and suggest moving the explanation up.
   - **Explained but used only once**: suggest dropping the acronym and keeping the full words.
   - **Buzzwords**: give one plain alternative per hit ("use" for "leverage", "smooth" for "seamless"). Do not claim a buzzword is always wrong; it may be fine for a specialist audience.
5. Do not rewrite the whole draft unless asked. Quote the line, show the fix, move on.
6. Words in the built-in "well known" list (such as PDF, FAQ, URL, CEO) are skipped. Ask the user if their audience would not know one of them.

## Example output

```
Words: 63
Undefined acronyms: CTA (line 1, x1), ROI (line 3, x1), KPI (line 4, x1)
Explained but used only once (drop the acronym?): SEO, UGC
Buzzwords: "game-changer" (line 3), "seamless" (line 3)
```

(From the built-in made-up sample.)

## Limits

- Detection is pattern-based. A definition is recognised as "Full Name (ACR)" with matching initials, or "ACR (explanation)", or "ACR stands for". Unusual phrasings may be reported as undefined.
- All-caps words of five letters or more (NEVER, STOP) are treated as emphasis, not acronyms. Longer acronyms are missed.
- Acronyms with a trailing plural "s" are merged with the singular.
- Buzzword and "well known" lists are short and English only. Add audience knowledge with `--known`.
- It does not judge whether a sentence is clear; it only flags candidates.

## Testing

```bash
python3 scripts/jargon_check.py --selftest
```

Should print the sample report and `selftest OK`. Tested on Hermes v0.23.6 on 2026-12-07 (selftest plus a small custom draft, using `--known` and `--json`).
