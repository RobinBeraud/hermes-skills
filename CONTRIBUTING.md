# Contributing to hermes-skills

Thanks for helping. This repository is a library of skills for [Hermes Agent](https://github.com/NousResearch/hermes-agent). A skill is a folder with a `SKILL.md` file and, when useful, small scripts the agent can run.

Every kind of contribution is welcome: a new skill, a fix to an existing one, a test, a clearer explanation, or a report that a skill no longer works with the current version of Hermes.

## Add a skill in five steps

1. **Pick a category folder** (`content-creation`, `devops`, `research`, ...). Create a new folder only if nothing fits.
2. **Create `<category>/<skill-name>/SKILL.md`.** Start from [docs/skill-template.md](docs/skill-template.md). The `name` in the frontmatter must be the same as the folder name.
3. **Put scripts in `<skill-name>/scripts/`.** Prefer the Python standard library, so the skill works without any install step. If you need a package, say so in the Requirements section.
4. **Check your work locally:**

   ```bash
   python3 tools/validate_skills.py --write-index
   python3 -m unittest discover -s tests -v
   ```

   The first command also regenerates `INDEX.md`: commit it with your skill, because CI checks that it is up to date.

5. **Open a pull request.** One skill per pull request is easiest to review. CI runs the same checks, with `--check-index` instead of `--write-index`, so it fails if `INDEX.md` was not regenerated.

## What a good skill looks like

- **It says when to use it.** The `description` is what the agent reads to decide whether to load the skill, so make it concrete: what it does, and in which situation.
- **It is honest about its limits.** Say what the skill does not do and what can go wrong.
- **It never contains a secret.** Credentials come from environment variables. The validator rejects anything that looks like a key, and versioned `.env` files.
- **It does not invent facts.** A skill that writes content must work from what the user provides and must not make up figures, quotes or sources.
- **It is safe by default.** Read-only where possible. Anything that sends, publishes, deletes or spends money asks for confirmation first.
- **It is tested where it has code.** A script with logic deserves a small `unittest` module in `tests/`.

## Fix or review an existing skill

Skills age: APIs change and Hermes evolves. If you tried a skill and it failed, open an issue with the Hermes version, what you ran, and what happened. A pull request with the fix is even better.

## How this repository is maintained

Part of the catalogue is drafted by a scheduled job that proposes one skill a day through a pull request. Each of those passes the validator (structure, secrets, syntax) before it is merged. Contributions and corrections from people who actually use the skills take priority over that job.

## Third-party work

If your skill ports or adapts work by another author, keep their licence file in the skill folder and credit them in the `SKILL.md` and in the README row. See `seo/seo-suite` for an example.

## Licence

By contributing, you agree that your contribution is released under the [MIT licence](LICENSE) of this repository.
