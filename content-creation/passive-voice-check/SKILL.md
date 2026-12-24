---
name: passive-voice-check
description: Find passive-voice sentences ("the video was filmed", "mistakes were made") in a draft, show which ones hide who did the action, and help rewrite the ones that weaken the text. Use before publishing a post, newsletter, script or caption that sounds distant or vague.
version: 1.0.0
platforms: [linux, macos]
metadata:
  hermes:
    tags: [writing, editing, style, blog, newsletter, scripts, creators]
    category: content-creation
    requires_toolsets: [terminal]
---

# Passive Voice Check

"The video was filmed in one take" says what happened but not who did it. A few sentences like this are fine. A whole post of them sounds distant, corporate and slightly evasive. This skill finds passive-voice sentences in a draft, separates the ones that name the doer ("recorded by a friend") from the ones that hide it ("mistakes were never mentioned"), and lets the agent suggest active rewrites in your voice.

It only looks at sentence structure. It does not judge ideas, facts or tone.

## When to use

- A post or newsletter sounds stiff, formal or "press-release"-like.
- You write about results, launches or problems and want to be clear about who did what.
- You edit a script or caption and want direct, spoken-style sentences.
- You want a quick before/after check after an editing pass.

## Requirements

- Python 3 (standard library only). No API key, no network access.
- The draft as a plain text or Markdown file. Front matter, code blocks, headings, lists, quotes and tables are skipped.

## Usage

1. Save the draft, for example `/tmp/draft.md`.
2. Run:

```bash
python3 scripts/passive_voice.py /tmp/draft.md
```

   Options:
   - `--share 0.25` and `--min-sentences 8`: if more than this share of sentences is passive (and the text has enough sentences) a `[SHARE]` line is printed.
   - `--json`: machine-readable output. `-` instead of a file name reads standard input.
   - Exit code is 1 when at least one passive sentence is found, 0 otherwise.
3. The agent then handles each flag with these rules:
   - **Keep legitimate passives.** Use passive when the doer is unknown or unimportant ("The bridge was built in 1932"), when the receiver is the real subject ("Your order is shipped within two days"), or in a formal setting that requires it. Say so and leave them.
   - **NO-DOER**: ask who did it. If the author knows, rewrite with that person as the subject ("I never mentioned the mistakes"). If hiding the doer is a problem (blame, a promise, a disclosure), point it out. Do not invent a doer: if the draft does not say, ask the author.
   - **BY**: the doer is named, so the sentence is clear already. Offer the active version ("A friend recorded the audio") only if it reads better.
   - **SHARE**: rewrite only a handful of the sentences, not all of them, so the voice stays natural.
   - Never change facts, numbers, names or claims. Show each rewrite next to the original.
4. Apply the edits to a copy, run the script again and show the summary line before and after.

## Example output

Fictional draft saved as `/tmp/sample_passive.md`:

```
/tmp/sample_passive.md: 8 sentences, 7 passive (88%), 5 without a named doer
[NO-DOER] line 3: "was filmed"  <- The video was filmed in one take.
[BY] line 3: "was recorded by"  <- The audio was recorded by a friend.
[NO-DOER] line 3: "were never mentioned"  <- Mistakes were never mentioned.
[NO-DOER] line 3: "been redesigned"  <- The thumbnail has been redesigned twice.
[NO-DOER] line 5: "are answered"  <- Your questions are answered every Friday.
[BY] line 5: "is sent by"  <- The newsletter is sent by me.
[NO-DOER] line 7: "was not changed"  <- The plan was not changed.
[SHARE] 88% of sentences are passive (more than the limit).
[FIX] 7 spot(s) to look at.
```

The agent might rewrite "Your questions are answered every Friday" as "I answer your questions every Friday."

## Limits

- It is a pattern matcher, not a grammar parser. It looks for a form of "to be" followed by a past participle (words ending in -ed or -en, plus a list of common irregular ones). It will miss passives with "get" ("got fired") and some irregular verbs, and it may flag a few sentences that are not really passive.
- Participles that usually behave like adjectives ("was tired", "was excited", "is interested") are skipped through a built-in list, which is not exhaustive.
- The "named doer" test only checks for the word "by" right after the participle.
- English only, with English-style punctuation. A few abbreviations such as "Dr." are handled, others may split a sentence wrongly.
- The 25% share threshold is a common-sense default, not a rule from a study. Change it for your format.
- It cannot tell whether a passive is deliberate. The decision stays with the author.

## Testing

```bash
python3 scripts/passive_voice.py --selftest
```

The self-test checks that a sample with passives is flagged (with and without a named doer), that adjective-like participles ("was tired") are ignored, that an active sample passes, and that front matter, headings, code blocks and empty input are handled. It prints `selftest passed`.

Tested on Hermes v1.0.2 on 2026-12-24 (self-test and a run on a fictional sample file).
