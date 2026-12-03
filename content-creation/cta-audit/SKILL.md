---
name: cta-audit
description: Check whether a post, newsletter, video script or caption has one clear call to action, in the right place, and flag missing, competing, vague or pushy asks. Use before publishing any content that should make the reader do something.
version: 1.0.0
platforms: [linux, macos]
metadata:
  hermes:
    tags: [cta, call-to-action, copywriting, newsletter, social-media, creator]
    category: content-creation
    requires_toolsets: [terminal]
---

# CTA Audit

Finds every "call to action" in a draft (reply, follow, share, click, buy, book) and tells the author whether the reader would know what to do next. The agent then fixes only the weak spots and keeps the author's voice.

## When to use
- The user asks "does my post have a clear CTA?", "why does nobody reply / click / sign up?", or "is my ending weak?".
- Before publishing a newsletter, LinkedIn post, caption, video script, podcast outro or sales email.
- To compare several drafts (or a batch of past posts) and see which ones ask for nothing, or ask for too much.
- Not for judging whether the offer itself is good, nor for predicting results.

## Requirements
- Python 3 (standard library only). No API key, no network.
- The draft as a text file, or pasted in chat (the agent saves it to a temporary file).
- Several posts can go in one file, separated by a line containing only `---`.
- English and French phrases are recognised.

## Usage
1. Save the draft(s) to `/tmp/drafts.txt`.
2. Run the audit (the script is in this skill's `scripts/` folder):
   ```bash
   python3 scripts/cta_audit.py /tmp/drafts.txt
   python3 scripts/cta_audit.py /tmp/drafts.txt --max-asks 2   # tolerate two kinds of asks
   python3 scripts/cta_audit.py /tmp/drafts.txt --json
   cat /tmp/drafts.txt | python3 scripts/cta_audit.py -
   ```
3. Explain the result in plain words. The flags mean:
   - `NO_CTA`: nothing tells the reader what to do next.
   - `COMPETING_ASKS`: several different asks (follow AND buy AND book). Readers freeze or pick none.
   - `TOO_EARLY` / `NOT_AT_END`: the ask comes before the value, or readers who finish the text see no next step.
   - `VAGUE`: only generic asks such as "let me know" or "check it out".
   - `BARE_LINK`: a link without a sentence saying why to click.
   - `URGENCY`: pressure wording ("today", "last chance"). Keep it only if the deadline is real; never invent scarcity.
   - `REPETITIVE`: more than three CTA sentences.
4. Rewrite only the flagged parts. Rules for the agent:
   - Pick ONE main action per piece, matching the goal the author states (ask the author if unknown).
   - Make it specific: what to do, where, and what the reader gets. Example: "Reply with the one tool you would drop first" instead of "Let me know".
   - Put it after the value, usually in the last paragraph.
   - If the content is sponsored or has affiliate links, the disclosure must stay visible; never remove it.
   - Show before/after pairs, then re-run the script and report the new result.
5. A closing question counts as a "comment" ask. A secondary, softer ask (for example "share if useful") is fine when the user raises `--max-asks`.

## Example output
```
Post 1: 69 words, 2 CTA sentence(s), ask types: comment
  at 86% (comment): Which planning method do you use?
  at 94% (comment): Reply with one sentence.
  OK: one clear ask, no problems found.
Post 2: 22 words, 5 CTA sentence(s), ask types: book, buy, click, follow
  at 9% (follow): Follow me for more tips.
  ...
  ! COMPETING_ASKS: 4 different asks (book, buy, click, follow). Pick one main action.
  ! URGENCY: pressure wording found. Keep it only if the deadline is real.
  ! REPETITIVE: 5 CTA sentences. Keep the strongest one or two.
Post 3: 5 words, 1 CTA sentence(s), ask types: none
  ! BARE_LINK: a link with no verb. Add a sentence saying why to click.
```

## Limits
- Detection is based on a list of common phrases and on links. Unusual wording ("Come hang out with me") is missed, and some ordinary sentences can be flagged ("I like to visit new cities" matches "visit"). Treat the output as a checklist and read the flagged sentences.
- It does not know the author's goal, so "one clear ask" must be judged against that goal.
- Position is measured as a share of the words, which is rough for very short posts.
- Only English and French phrases. Emoji-only or image-only calls to action are not seen.
- It does not measure how well a CTA performs.

## Testing
- `python3 scripts/cta_audit.py --selftest` should print `selftest OK` (covers no CTA, competing asks, bare link, vague ask, closing question, French, post splitting).
- Run it on a sample file with three posts (one good, one overloaded, one bare link) and check each is flagged as expected.
- Tested on Hermes 0.23.6 on 2026-12-03 (selftest, a three-post sample file, JSON output, stdin input).
