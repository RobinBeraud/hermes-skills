# Security

Skills run on your machine with the permissions of your agent, so read a skill before you install it. `hermes skills inspect <path>` shows a skill without installing anything.

## Report a problem

If you find a skill that leaks data, runs something unsafe or contains a secret, please do not open a public issue. Use the private reporting of GitHub instead: **Security** tab of this repository, then **Report a vulnerability**.

You should get an answer within a week.

## What the repository checks

Every pull request runs `tools/validate_skills.py`, which rejects files that look like they contain API keys, tokens or private keys, and versioned `.env` files. This is a safety net, not a guarantee.
