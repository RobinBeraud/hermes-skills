# Skill template

Copy the block below into `<category>/<skill-name>/SKILL.md` and fill it in. The `name` must be the same as the folder name.

```markdown
---
name: my-skill-name
description: One or two sentences. What the skill does, and when the agent should use it.
version: 1.0.0
platforms: [linux, macos]
metadata:
  hermes:
    tags: [tag-one, tag-two]
    category: my-category
    requires_toolsets: [terminal]
---

# My Skill Name

One paragraph: the problem this skill solves and the result the user gets.

## When to use

- A sentence the user might say.
- A situation that should trigger the skill.

## Requirements

- Python 3 (standard library only), or the packages and environment variables you need.

## Usage

1. What the agent asks the user for.
2. The command to run, with a real example.
3. How to read the output.

## Limits

- What the skill does not do.
- What can go wrong, and what the agent should do then.
```

Optional folders next to `SKILL.md`: `scripts/` for code the agent runs, `references/` for longer documentation the agent reads on demand.
