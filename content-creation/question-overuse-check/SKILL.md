---
name: question-overuse-check
description: Count the questions in a draft and flag rhetorical-question habits (runs of back-to-back questions, paragraphs that open with a question, questions answered at once by a short sentence), then help the author rewrite the extras. Use when a post, newsletter or script reads like a sales pitch or a quiz.
version: 1.0.0
platforms: [linux, macos]
metadata:
  hermes:
    tags: [writing, style, editing, blog, newsletter, creators, rhetorical-questions]
    category: content-creation
    requires_toolsets: [terminal]
---

# Question Overuse Check

A well-placed question pulls a reader in. Ten of them make the reader feel interrogated. The usual pattern is easy to recognise: "Tired of X? Want Y? Why does it matter? Because Z." It is a habit of ad copy and of machine-written drafts, and after the third time readers stop answering in their head and start skimming.

This skill runs a small local script that counts the questions in a draft, shows how dense they are per 100 words, and lists three specific habits: runs of questions in a row, paragraphs that open with a question, and a question answered right away by a very short sentence. The agent then helps the author keep the best one or two and rewrite the rest.

## When to use

- A newsletter or blog post feels like a sales page.
- You used an assistant to draft text and want to remove its most recognisable tic.
- You are writing a video or podcast script and the host keeps asking the audience things.
- You want to check that the questions in a post are on purpose, not a reflex.

## Requirements

- Python 3 (standard library only). No API key, no network access.
- The draft as a plain text or Markdown file. Front matter, fenced code, inline code, link targets, headings, block quotes (lines starting with `>`) and text inside double quotes are ignored.

## Usage

1. Save the draft, for example `/tmp/draft.md`.
2. Run the check:

```bash
python3 scripts/question_check.py /tmp/draft.md
```

   Options:
   - `--max-per-100 1.5` (default): questions per 100 words allowed. A draft is flagged when it is above the limit and has at least 3 questions, when there is any run of 2 or more questions in a row, when 3 or more paragraphs open with a question, or when 2 or more questions are answered at once by a sentence of 6 words or fewer.
   - `--json`: machine-readable output.
   - `-` instead of a file name: read standard input.
   The exit code is 1 when the draft is flagged, 0 otherwise.
3. Output: a summary line (words, question count, density, verdict). If flagged, one line per finding tagged `[RUN]`, `[OPENER]` or `[SELF-ANSWER]`, then a `[FIX]` line.
4. The agent then follows these rules:
   - Do not ban questions. Ask the author which one or two questions are the real hook; keep those. If the author does not answer, keep the first question of the piece and any question in the final call to action.
   - For `[RUN]`: merge the run into a single question, or turn it into a statement ("Many people feel stuck with the same old ideas.").
   - For `[OPENER]`: start the paragraph with the claim instead. The question usually hides it.
   - For `[SELF-ANSWER]`: turn "Why does it matter? Because ideas need room." into one sentence: "It matters because ideas need room."
   - Edit a copy and change only the flagged sentences. Never change the meaning, add facts, or invent examples.
   - Run the script again and show the before and after counts.

## Example output

Fictional draft saved as `/tmp/sample_questions.md`:

```
/tmp/sample_questions.md: 49 words | 6 question(s) (12.2/100 words) | FLAGGED
[RUN] line 3: 3 questions in a row: Ever felt stuck? Tired of the same old ideas? Want a fix?
[OPENER] line 3: paragraph starts with a question: Ever felt stuck?
[OPENER] line 7: paragraph starts with a question: Why does it matter?
[OPENER] line 9: paragraph starts with a question: What if you could try it this week?
[SELF-ANSWER] line 7: Why does it matter? Because ideas need room.
[SELF-ANSWER] line 9: What if you could try it this week? Give it ten minutes.
[FIX] Keep the one or two questions that really pull the reader in. Turn the others into statements, or merge a run of questions into one.
```

A calm draft prints a single line ending in `| ok`.

## Limits

- It counts habits, not quality. A good question is fine and the script cannot tell a good one from a weak one.
- A question is any sentence ending in a question mark. Sentence splitting is simple (full stop, question mark or exclamation mark followed by a space), so abbreviations such as "e.g." can cut a sentence in two.
- The limits (1.5 per 100 words, runs of 2, and so on) are rules of thumb. Tutorials and FAQ pages legitimately use many questions; raise the limit for them.
- Only the question mark is detected. Questions written without one are not counted.
- Quoted speech between straight or curly double quotes is skipped.
- Tuned for English. The advice on rewriting is written for English.

## Testing

```bash
python3 scripts/question_check.py --selftest
```

Prints `SELFTEST OK` when the script counts questions, finds runs, openers and self-answers, stays quiet on a calm draft, and ignores code, quotes, headings and links. Also run it on the sample file above.

Tested on Hermes v1.0.2 (2026.9.24) on 2027-01-01.
