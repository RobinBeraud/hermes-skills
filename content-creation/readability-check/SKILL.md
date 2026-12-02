---
name: readability-check
description: Measure how easy a caption, post, newsletter or script is to read, then point at the long sentences, heavy words and dense paragraphs to fix. Use before publishing any written copy.
version: 1.0.0
platforms: [linux, macos]
metadata:
  hermes:
    tags: [writing, readability, newsletter, caption, linkedin, creator]
    category: content-creation
    requires_toolsets: [terminal]
---

# Readability Check

Gives a draft a reading-ease score and a short fix list: which sentences are too long, which words are heavy, which paragraphs are walls of text. The agent then rewrites only those spots and re-scores, so the author's voice stays intact.

## When to use
- The user has a newsletter, blog post, LinkedIn post, caption, video script or landing-page text and asks "is this easy to read?", "is this too complicated?" or "make it clearer".
- Before publishing, to compare two versions of the same draft (the score is most useful as a before/after comparison).
- Not for judging whether the content is good or true, only how easy the sentences are to follow.

## Requirements
- Python 3 (standard library only). No API key, no network.
- The draft as a plain text file, or pasted in chat (the agent saves it to a temporary file).
- Supports English (`--lang en`, default) and French (`--lang fr`).

## Usage
1. Save the draft to `/tmp/draft.txt`. Separate paragraphs with a blank line. Links, hashtags, @mentions and markdown headings are ignored automatically.
2. Run the check (the script lives in this skill's `scripts/` folder):
   ```bash
   python3 scripts/readability.py /tmp/draft.txt
   python3 scripts/readability.py /tmp/draft.txt --lang fr --max-sentence 20
   python3 scripts/readability.py /tmp/draft.txt --json
   ```
   Pasted text also works: `cat /tmp/draft.txt | python3 scripts/readability.py -`
3. Read the result for the user in plain words, no formulas. Rough guide for the reading-ease score: 70 and above is comfortable for a general audience, 60 to 70 is plain standard writing, below 50 is demanding. Say that the target depends on the audience: a technical newsletter can score lower than a social caption.
4. Rewrite ONLY the flagged items: split each long sentence in two, swap a heavy word for a simpler one when the meaning stays the same, break dense paragraphs after a natural pause. Keep the author's tone, jokes and key terms. Show the changes as before/after pairs.
5. Re-run the script on the new version and report both scores. If the score went up but the text lost its personality, say so and let the user choose.

Default thresholds: a sentence is "long" above 25 words (change with `--max-sentence`), a paragraph is "dense" above 4 sentences or 80 words (good for phones).

## Example output
```
Words: 87 | Sentences: 7 | Paragraphs: 3
Avg sentence: 12.4 words | Avg syllables/word: 1.47
Reading ease: 69.8 (plain, standard) | US grade ~6.6
Long sentences:
  - (44 words) Over the last few months, while I was travelling through several countries and trying to keep up with my weekly newsletter and my video sche
Long words to consider swapping: incredibly, complicated
```

## Limits
- Scores are estimates. Syllables are guessed from spelling, so unusual words, names and acronyms can be off. Use the score to compare two drafts, not as a verdict.
- English uses the Flesch reading-ease and Flesch-Kincaid grade formulas. French uses an adapted reading-ease formula and gives no grade level. Other languages are not supported.
- Short texts (a few sentences) give noisy scores.
- Does not check grammar, tone, facts or whether the text is persuasive. Lists, poems and texts without full stops are split poorly.

## Testing
- `python3 scripts/readability.py --selftest` should print `selftest OK` (checks scoring on easy and hard text, French, sentence splitting, empty input).
- Try a draft you know is dense: the long sentences should be listed.
- Tested on Hermes 0.23.1 on 2026-12-02 (selftest, an English sample file, and French text via stdin).
