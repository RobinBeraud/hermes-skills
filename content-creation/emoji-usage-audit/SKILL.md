---
name: emoji-usage-audit
description: Audit the emoji use in a batch of social posts or captions (too many, long clusters, emoji bullets, emoji-only posts) and suggest cleaner rewrites. Use before scheduling posts or when readers or screen-reader users find your captions noisy.
version: 1.0.0
platforms: [linux, macos]
metadata:
  hermes:
    tags: [social-media, emoji, accessibility, captions, editing]
    category: content-creation
    requires_toolsets: [terminal]
---

# Emoji Usage Audit

Emojis add tone, but a caption with a wall of them is tiring to read, and screen readers announce every emoji by its name ("fire, fire, fire, fire"). This skill counts emojis in a batch of posts, flags the patterns that usually hurt readability, and has the agent propose lighter rewrites that keep your voice.

## When to use

- You are about to schedule a week of posts and want a quick sanity check.
- You suspect your captions all lean on the same two or three emojis.
- You want your posts to stay readable for people using a screen reader.
- You are comparing the emoji habits of your older posts with your recent ones.

## Requirements

- Python 3 (standard library only). No account, no API key, nothing is sent over the network.
- Your posts as a text file (posts separated by a line containing only `---`) or as a CSV export with one column holding the caption text.

## Usage

1. Put your posts in a file, for example `posts.txt`, separated by `---` lines. For a CSV export, note the name of the caption column.
2. Run the audit (the script is in this skill's `scripts/` folder):

```bash
python3 scripts/emoji_audit.py posts.txt
python3 scripts/emoji_audit.py export.csv --csv --column caption
python3 scripts/emoji_audit.py posts.txt --max-emojis 3 --max-cluster 2   # stricter limits
python3 scripts/emoji_audit.py posts.txt --json                          # machine-readable
```

3. Read the report. What the script flags:
   - more emojis than `--max-emojis` (default 5) in one post
   - a high number of emojis compared with words
   - a run of more than `--max-cluster` emojis in a row (default 3)
   - three or more lines where most lines start with an emoji (emoji bullets)
   - the same emoji repeated four times or more in one post
   - posts made only of emojis
4. For each flagged post, the agent should then:
   - show the original text and the specific flag;
   - propose one rewrite that keeps the message and the tone, using fewer emojis placed after a phrase rather than inside it;
   - keep any emoji that carries meaning (for example a flag that names a country) and say why it stays;
   - never change facts, links, hashtags or mentions.
5. Ask the author to approve each rewrite. The thresholds are guidelines, not rules: a playful brand may want more emojis. If the author says so, rerun with higher limits.

## Example output

```
Posts analysed: 4 | with at least one flag: 3 | average emojis per post: 4.0
Most used: 🎉 x5, 🔥 x4, ✅ x4, 🎬 x1, 🚀 x1

#1 "New video is live! 🎬🔥🔥🔥🔥🚀 Go watch it now 🎉🎉..."  (8 emojis, 8 words)
  - too many emojis: 8 (limit 5)
  - high emoji-to-word ratio: 8 emojis for 8 words
  - emoji cluster of 6 in a row (limit 3): screen readers read every name aloud
  - same emoji repeated 4 times: 🔥

#4 "🎉🎉🎉..."  (3 emojis, 0 words)
  - emoji-only post: unreadable for screen-reader users and gives search nothing to index
```

Suggested rewrite for post 1: "New video is live 🎬 Go watch it now 🎉"

## Limits

- Emoji detection uses Unicode ranges built into the script. Very new emojis, or unusual symbols, may be missed or miscounted.
- It counts and flags patterns only. It cannot judge tone, brand fit or whether an emoji is the right one.
- The default limits are common-sense starting points, not measured rules, and no claim is made about how emojis affect reach on any platform.
- Screen readers differ in how they read emojis; the flags are a prompt to check, not proof of a problem.
- Hashtags, links and mentions are treated as ordinary text.

## Testing

```bash
python3 scripts/emoji_audit.py --selftest     # prints "selftest OK"
```

The selftest covers single emojis, family and flag emojis, skin tones, keycaps, plain text with no emojis, each flag rule, and reading both text and CSV inputs. A run on four fictional posts produced the report shown above.

Status: tested (script). The agent rewrite step is a guideline and has not been measured.
Tested on Hermes v1.0.2 on 2026-12-16.
