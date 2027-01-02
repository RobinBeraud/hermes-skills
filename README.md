<p align="center"><img src="assets/banner.png" alt="hermes-skills: open-source skills for Hermes Agent" width="100%"></p>

<p align="center">
  <h1 align="center">hermes-skills</h1>
  <p align="center">Open-source skills for <a href="https://github.com/NousResearch/hermes-agent">Hermes Agent</a>. One command to install, every skill validated in CI, MIT licensed.</p>
</p>

<p align="center">
  <a href="https://github.com/RobinBeraud/hermes-skills/stargazers"><img src="https://img.shields.io/github/stars/RobinBeraud/hermes-skills?style=flat-square" alt="Stars"></a>
  <a href="https://dev.to/robinberaud"><img src="https://img.shields.io/badge/Dev.to-articles-0a0a0a?style=flat-square&logo=devdotto" alt="Dev.to"></a>
  <a href="https://github.com/RobinBeraud/hermes-skills/actions/workflows/validate.yml"><img src="https://img.shields.io/github/actions/workflow/status/RobinBeraud/hermes-skills/validate.yml?branch=main&style=flat-square&label=validate" alt="CI status"></a>
  <img src="https://img.shields.io/badge/skills-121-blue?style=flat-square" alt="Skills count">
  <a href="LICENSE"><img src="https://img.shields.io/badge/license-MIT-green?style=flat-square" alt="License"></a>
  <a href="CONTRIBUTING.md"><img src="https://img.shields.io/badge/PRs-welcome-brightgreen?style=flat-square" alt="PRs welcome"></a>
</p>

```bash
hermes skills install RobinBeraud/hermes-skills/security/env-secrets-scanner
```

<p align="center"><sub>Swap the last part for any <code>category/skill</code> below. The skill count covers installable skills only: the 26 guides bundled inside <code>seo/seo-suite</code> are not counted.</sub></p>

---

## See it in action

<p align="center"><img src="assets/demo.gif" alt="env-secrets-scanner finding leaked secrets before a commit" width="720"></p>

## Install a skill (one command)

Hermes can install any skill straight from this repo, with a security scan and a confirmation prompt:

```bash
hermes skills inspect RobinBeraud/hermes-skills/security/env-secrets-scanner   # preview, installs nothing
hermes skills install RobinBeraud/hermes-skills/security/env-secrets-scanner   # install
```

Replace the path with any skill folder listed below (`<category>/<skill>`).

## What are Hermes Skills?

Skills are Markdown files that give Hermes contextual knowledge and reusable code patterns to interact with external services. Drop a `SKILL.md` into `~/.hermes/skills/` and your agent knows how to use the service.

## Available Skills

### 🆕 Latest additions
| Skill | Description | Added |
|-------|-------------|-------|
<!-- LATEST -->
| [capitalization-consistency-check](content-creation/capitalization-consistency-check/SKILL.md) | Check a blog post, newsletter or script draft for inconsistent capitalization (Title Case mixed with sentence case in headings, a brand name | 2027-01-02 |
| [question-overuse-check](content-creation/question-overuse-check/SKILL.md) | Count the questions in a draft and flag rhetorical-question habits (runs of back-to-back questions, paragraphs that open with a question, qu | 2027-01-01 |
| [dash-overuse-check](content-creation/dash-overuse-check/SKILL.md) | Count dashes used as punctuation (em dashes, spaced hyphens, double hyphens) in a draft, flag sentences that lean on them, and help the auth | 2026-12-31 |
| [contraction-consistency-check](content-creation/contraction-consistency-check/SKILL.md) | Detect drafts that mix contractions ("don't", "I'm") with full forms ("do not", "I am") and help the author settle on one voice, casual or f | 2026-12-30 |
| [vague-quantity-check](content-creation/vague-quantity-check/SKILL.md) | Find vague amounts, sizes, time words and unmeasured results ("a lot of", "huge", "recently", "much better") in a draft and help the author  | 2026-12-29 |
| [emphasis-overuse-check](content-creation/emphasis-overuse-check/SKILL.md) | Count exclamation marks, ALL-CAPS words, bold spans and stacked punctuation (!!!, ?!) in a draft and help the author keep emphasis only wher | 2026-12-28 |
| [duplicate-topic-check](content-creation/duplicate-topic-check/SKILL.md) | Compare a list of new content ideas against your past post, video or newsletter titles and flag ideas that repeat something you already publ | 2026-12-27 |
| [number-format-check](content-creation/number-format-check/SKILL.md) | Scan a draft (post, newsletter, script, caption) for inconsistent number formats such as 1,500 vs 1500, 3.5 vs 3,5, 50% vs 50 percent, $20 v | 2026-12-26 |
| [spelling-consistency-check](content-creation/spelling-consistency-check/SKILL.md) | Scan a draft (blog post, newsletter, caption, script) for small inconsistencies such as doubled words, mixed US/UK spelling, one term writte | 2026-12-25 |
| [passive-voice-check](content-creation/passive-voice-check/SKILL.md) | Find passive-voice sentences ("the video was filmed", "mistakes were made") in a draft, show which ones hide who did the action, and help re | 2026-12-24 |
| [sentence-opener-check](content-creation/sentence-opener-check/SKILL.md) | Check a draft (post, newsletter, script, caption) for sentences or paragraphs that keep starting with the same word ("I... I... I...", "Then | 2026-12-23 |
| [hedging-language-check](content-creation/hedging-language-check/SKILL.md) | Scan a draft (blog post, newsletter, caption, video script) for hedging words and self-doubt such as "I think", "maybe", "kind of", "just",  | 2026-12-22 |
| [paragraph-rhythm-check](content-creation/paragraph-rhythm-check/SKILL.md) | Check a draft (blog post, newsletter, script, long caption) for walls of text, runs of same-length sentences and strings of one-line paragra | 2026-12-21 |
| [stock-phrase-check](content-creation/stock-phrase-check/SKILL.md) | Scan a draft (blog post, newsletter, caption, video script) for stock phrases, hype words and empty transitions such as "in today's fast-pac | 2026-12-20 |
| [talk-time-balance](content-creation/talk-time-balance/SKILL.md) | Measure who talks how much in a labelled interview, podcast or webinar transcript (word share, turns, questions, longest monologue) and flag | 2026-12-19 |
| [heading-structure-check](content-creation/heading-structure-check/SKILL.md) | Check the headings of a blog post or article draft (Markdown) for skipped levels, several titles, vague or duplicate headings and sections t | 2026-12-18 |
| [link-anchor-text-check](content-creation/link-anchor-text-check/SKILL.md) | Check the links in a blog post, newsletter or caption draft for vague link text like "click here", broken Markdown links, empty links, repea | 2026-12-17 |
| [emoji-usage-audit](content-creation/emoji-usage-audit/SKILL.md) | Audit the emoji use in a batch of social posts or captions (too many, long clusters, emoji bullets, emoji-only posts) and suggest cleaner re | 2026-12-16 |
| [reader-focus-check](content-creation/reader-focus-check/SKILL.md) | Measures how much a draft talks about the writer (I, my, we) versus the reader (you, your) and points at paragraphs that never address the r | 2026-12-15 |
| [quotable-line-finder](content-creation/quotable-line-finder/SKILL.md) | Find short, self-contained, quotable lines in a video transcript, subtitle file or article, then turn the best ones into quote cards, post h | 2026-12-14 |
| [posting-cadence-check](content-creation/posting-cadence-check/SKILL.md) | Read the publish dates of your posts, videos or newsletters and show your real posting rhythm (silences, empty weeks, weekday spread) so you | 2026-12-13 |
| [promise-count-check](content-creation/promise-count-check/SKILL.md) | Checks that a number promised in a title or intro ("7 tips", "Top 5") matches the items actually delivered in a post, newsletter or script,  | 2026-12-12 |
| [outdated-reference-check](content-creation/outdated-reference-check/SKILL.md) | Scans old blog posts, newsletters or scripts for wording that has gone stale (old years, "this month", "coming soon", prices, version number | 2026-12-11 |
| [audience-question-miner](content-creation/audience-question-miner/SKILL.md) | Finds the questions your audience keeps asking in comments, DMs or survey answers, groups them into themes, and turns the biggest themes int | 2026-12-10 |
| [repeat-phrase-audit](content-creation/repeat-phrase-audit/SKILL.md) | Finds the phrases, openings and closing lines you repeat across several of your posts, scripts or newsletters, and suggests fresh alternativ | 2026-12-09 |
| [unsourced-claim-check](content-creation/unsourced-claim-check/SKILL.md) | Scans a post, script or newsletter draft for statistics, vague authority ("studies show"), absolute words, superlatives and result promises  | 2026-12-08 |
| [jargon-acronym-check](content-creation/jargon-acronym-check/SKILL.md) | Finds acronyms that are never explained, acronyms used before their definition, and stock buzzwords in a draft (post, newsletter, script, pi | 2026-12-07 |
| [hashtag-set-audit](content-creation/hashtag-set-audit/SKILL.md) | Audit the hashtags of a social media post or a saved hashtag list (duplicates, singular/plural twins, too many, too long, digits-only, unrea | 2026-12-06 |
| [filler-word-check](content-creation/filler-word-check/SKILL.md) | Counts filler words ("um", "you know", "basically") and repeated phrases in a video or podcast transcript, then suggests which lines to re-r | 2026-12-05 |
| [utm-link-builder](marketing/utm-link-builder/SKILL.md) | Builds consistently tagged UTM tracking links for social posts, newsletters and bio links, and audits existing links for spelling drift; use | 2026-12-04 |
| [cta-audit](content-creation/cta-audit/SKILL.md) | Check whether a post, newsletter, video script or caption has one clear call to action, in the right place, and flag missing, competing, vag | 2026-12-03 |
| [http-security-headers-check](security/http-security-headers-check/SKILL.md) | Inspect a URL's HTTP response headers for common security headers and report gaps with suggested values (contributed by [Vamsi-2581](https://github.com/Vamsi-2581)) | 2026-12-02 |
| [face-thumbnail](media/face-thumbnail/SKILL.md) | Article and video thumbnails with the same face every time and a big title: generated from reference photos, checked by a vision model, with fallbacks | 2026-12-02 |
| [readability-check](content-creation/readability-check/SKILL.md) | Measure how easy a caption, post, newsletter or script is to read, then point at the long sentences, heavy words and dense paragraphs to fix | 2026-12-02 |
| [voice-consistency-check](content-creation/voice-consistency-check/SKILL.md) | Compare a new draft (post, caption, newsletter) to your own past writing and flag where the tone drifts, plus any phrases you never want to  | 2026-12-01 |
| [script-timing-check](content-creation/script-timing-check/SKILL.md) | Estimate how long a video, Reel, Short or podcast script takes to say out loud, compare it to a target length, and flag sentences too long t | 2026-11-30 |
| [alt-text-audit](content-creation/alt-text-audit/SKILL.md) | Finds images with missing or poor alt text in Markdown or HTML posts, then writes clear, useful alt text for each one. Use before publishing | 2026-11-29 |
| [linkedin-post-reviewer](content-creation/linkedin-post-reviewer/SKILL.md) | Reviews a LinkedIn (or similar) post draft for hook, layout, readability, link and hashtag use and call to action, using countable checks pl | 2026-11-28 |
| [newsletter-subject-tester](marketing/newsletter-subject-tester/SKILL.md) | Generate several honest subject-line options for a newsletter issue, score them against explicit written criteria, and flag misleading or pu | 2026-11-27 |
| [subtitle-quality-check](content-creation/subtitle-quality-check/SKILL.md) | Checks an SRT or WebVTT subtitle file for reading speed, line length, overlaps and timing problems, then suggests fixes; use before uploadin | 2026-11-26 |
| [newsletter-from-week](content-creation/newsletter-from-week/SKILL.md) | Build a weekly newsletter draft from the posts, videos and episodes a creator published this week, with a subject line, short intro, pick of | 2026-11-25 |
| [collab-outreach](content-creation/collab-outreach/SKILL.md) | Draft short, personal collaboration messages to other creators from your notes on each profile, then lint the batch for generic flattery, mi | 2026-11-24 |
| [podcast-show-notes](media/podcast-show-notes/SKILL.md) | Turn a podcast or video-interview transcript into publish-ready show notes (title options, summary, timestamped key moments, links and resou | 2026-11-23 |
| [youtube-title-thumbnail-brief](content-creation/youtube-title-thumbnail-brief/SKILL.md) | Turn a video idea into several matching title + thumbnail pairs with a short designer brief, then check length, readability and honest wordi | 2026-11-22 |
| [ugc-brief-writer](marketing/ugc-brief-writer/SKILL.md) | Write a clear brief for UGC creators (goal, key messages, do and don't, deliverables, usage rights, disclosure, payment) and check it for ga | 2026-11-21 |
| [veille-pro](research/veille-pro/SKILL.md) | Daily professional watch for content creation: follows reference blogs and RSS feeds with blogwatcher-cli (Firecrawl fallback for blocked sites), then writes a sourced article brief  | 2026-11-20 |
| [caption-multiplatform](content-creation/caption-multiplatform/SKILL.md) | Adapts one caption idea into separate versions for Instagram, TikTok, LinkedIn and YouTube (length, tone, hashtags, call to action) and chec | 2026-11-20 |
| [transcript-to-chapters](media/transcript-to-chapters/SKILL.md) | Turn a timestamped transcript (SRT or VTT) into YouTube chapters, a short summary and quote candidates for social posts; use after recording | 2026-11-19 |
| [creator-analytics-digest](data-analysis/creator-analytics-digest/SKILL.md) | Turn a CSV export of post or video statistics (YouTube Studio, Instagram, TikTok, LinkedIn, any spreadsheet) into a plain-language digest of | 2026-11-18 |
| [sponsored-post-disclosure-check](content-creation/sponsored-post-disclosure-check/SKILL.md) | Checks that a sponsored or gifted social post shows the commercial relationship clearly (wording, position, hashtag burying) against an edit | 2026-11-17 |
| [comment-reply-assistant](content-creation/comment-reply-assistant/SKILL.md) | Sorts an export of comments into questions, praise, criticism and spam, then drafts replies in the creator's own voice for human approval. U | 2026-11-16 |
| [brand-deal-pitch](content-creation/brand-deal-pitch/SKILL.md) | Write a short, honest partnership pitch email to a brand (and a follow-up) from facts the creator provides, with checks against invented fig | 2026-11-15 |
| [media-kit-builder](content-creation/media-kit-builder/SKILL.md) | Build a clean, printable one-page HTML media kit from the figures a creator provides, refusing to invent statistics; use when a creator or f | 2026-11-14 |
| [content-calendar-30-days](content-creation/content-calendar-30-days/SKILL.md) | Build a 30-day editorial calendar from 3 content pillars, with topics, formats, platforms and recycling of past top posts; use when a creato | 2026-11-13 |
| [seo-suite](seo/seo-suite/SKILL.md) | Full SEO toolkit ported from claude-seo: site audits with a 0-100 score, technical SEO, Core Web Vitals, schema, AI search (GEO), local, backl | 2026-11-12 |
| [short-video-script](content-creation/short-video-script/SKILL.md) | Write a short-form video script (Reel, TikTok, YouTube Short) with a hook, tension, payoff, call to action, shot notes and caption chunks, t | 2026-11-12 |
| [hook-lab](content-creation/hook-lab/SKILL.md) | Generate 10 hooks for a post or video, then score them on explicit criteria (specificity, curiosity, promise kept) and flag over-promising.  | 2026-11-11 |
| [content-repurposer](content-creation/content-repurposer/SKILL.md) | Turns one article, transcribed video or podcast into several formats (LinkedIn post, carousel, thread, newsletter blurb, short-video script) | 2026-11-10 |
| [dependency-update-watch](software-development/dependency-update-watch/SKILL.md) | Check a requirements.txt or package.json against PyPI and the npm registry and report which pinned dependencies have major, minor or patch u | 2026-11-09 |
| [docker-compose-auditor](devops/docker-compose-auditor/SKILL.md) | Audit a docker-compose.yml for exposed databases, inline secrets, privileged containers, unpinned images, missing restart policies and healt | 2026-11-08 |
| [server-health-report](devops/server-health-report/SKILL.md) | Produce a read-only health report for a Linux server (disk, inodes, memory, swap, load, failed systemd units, pending updates, reboot flag)  | 2026-11-07 |
| [backup-verifier](devops/backup-verifier/SKILL.md) | Check that a backup file exists, is recent, is not suspiciously small, and actually decompresses, using one dependency-free Python script. U | 2026-11-06 |
| [seo-page-audit](seo/seo-page-audit/SKILL.md) | Audit the on-page SEO of a single URL or local HTML file (title, meta description, headings, canonical, images, links, content length) and g | 2026-11-05 |
| [readme-auditor](software-development/readme-auditor/SKILL.md) | Audit a README.md with a local script (title, intro, install, usage, code blocks, license, links) and get a 0-100 score plus prioritized fix | 2026-11-04 |
| [csv-quick-insights](data-analysis/csv-quick-insights/SKILL.md) | Profile an unfamiliar CSV in seconds with a stdlib-only Python script: column types, missing values, duplicates, numeric outliers, top categ | 2026-11-03 |
| [changelog-from-git](software-development/changelog-from-git/SKILL.md) | Generate a readable, grouped Markdown changelog from git history (Conventional Commits aware, PR numbers kept) between two refs; use when pr | 2026-11-02 |
| [sitemap-link-checker](web/sitemap-link-checker/SKILL.md) | Check a website for broken pages and dead outgoing links starting from its sitemap.xml, using one stdlib Python script; use it before a laun | 2026-11-01 |
| [flip-margin-calculator](finance/flip-margin-calculator/SKILL.md) | Compute the projected profit, margins, ROI, break-even resale price and sensitivity table of a buy-renovate-resell property deal from editab | 2026-10-31 |
| [invoice-to-ledger-csv](productivity/invoice-to-ledger-csv/SKILL.md) | Extract supplier, date, net, VAT, gross and a suggested category from invoice text or PDF files into an accounting-ready CSV, with total-con | 2026-10-30 |
| [real-estate-regulation-watch](research/real-estate-regulation-watch/SKILL.md) | Weekly watch on housing regulation news and French mortgage rates, built from public RSS feeds and the ECB open data API, with a source link | 2026-10-29 |
| [area-market-analysis](data-analysis/area-market-analysis/SKILL.md) | Analyse the residential property market of a French commune from open DVF sales data (volumes, median price per m2, apartments vs houses, tr | 2026-10-28 |
| [listing-alert-triage](automation/listing-alert-triage/SKILL.md) | Parse real-estate listing alert e-mails (plain text, HTML or .eml), extract price, surface and city, compute price per m2, compare it to ref | 2026-10-27 |
| [env-secrets-scanner](security/env-secrets-scanner/SKILL.md) | Scan a project folder or git-staged files for leaked secrets (.env files, API keys, private keys, passwords in URLs) before committing, with | 2026-10-26 |


### 🤖 AI Workforce (new: 20 agent roles)
Twenty roles for your Hermes agent, each with documented use cases and, for 13 of them, a tested stdlib script. See [ai-workforce/](ai-workforce/README.md).

| Role | What it does |
|------|--------------|
| [Idea Generator](ai-workforce/idea-generator/SKILL.md) · [Design Prototyper](ai-workforce/design-prototyper/SKILL.md) · [Product Critic](ai-workforce/product-critic/SKILL.md) | Brainstorm, prototype and critique |
| [Content Creator](ai-workforce/content-creator/SKILL.md) · [Content Transformer](ai-workforce/content-transformer/SKILL.md) · [Content Guardian](ai-workforce/content-guardian/SKILL.md) | Write, repurpose and screen content |
| [Data Visualizer](ai-workforce/data-visualizer/SKILL.md) · [Data Synthesizer](ai-workforce/data-synthesizer/SKILL.md) · [Data Forecaster](ai-workforce/data-forecaster/SKILL.md) | Chart, generate and forecast data |
| [Research Assistant](ai-workforce/research-assistant/SKILL.md) · [Trend Watcher](ai-workforce/trend-watcher/SKILL.md) · [Decision Optimizer](ai-workforce/decision-optimizer/SKILL.md) | Find evidence, spot trends, decide |
| [Anomaly Detector](ai-workforce/anomaly-detector/SKILL.md) · [Digital Twin](ai-workforce/digital-twin/SKILL.md) · [Digital Simulation](ai-workforce/digital-simulation/SKILL.md) · [Workflow Automaton](ai-workforce/workflow-automaton/SKILL.md) | Watch systems, simulate, automate |
| [Interactive Companion](ai-workforce/interactive-companion/SKILL.md) · [Journey Personalizer](ai-workforce/journey-personalizer/SKILL.md) · [Engagement Assessor](ai-workforce/engagement-assessor/SKILL.md) · [Engagement Booster](ai-workforce/engagement-booster/SKILL.md) | Guide, personalise and engage people |

### 🔬 Research
| Skill | Description | Requires |
|-------|-------------|----------|
| [Data Intelligence Router](research/data-intelligence-router/SKILL.md) | Route research questions to open APIs (OpenAlex, Crossref, arXiv, World Bank, ECB, NVD, Wikipedia...) through one keyless adapter with normalized JSON and provenance | — |
| [Veille pro](research/veille-pro/SKILL.md) | Daily watch of reference blogs and RSS feeds (blogwatcher-cli, Firecrawl fallback) that turns fresh sources into one sourced, non-duplicate article brief | blogwatcher-cli, optional FIRECRAWL_API_KEY |

### 🎨 Media
| Skill | Description | Requires |
|-------|-------------|----------|
| [Face Thumbnail](media/face-thumbnail/SKILL.md) | 1200x675 thumbnails with your face in a scene and a three-line title; works offline from your own photo, or generates and vision-checks the photo | Pillow (PhotoGPT + OpenAI keys for generation) |
| [Note Visual](media/note-visual/SKILL.md) | Hand-drawn style diagrams (compare, 2x2 matrix, funnel, steps) as PNG for Substack Notes / LinkedIn posts, exact text, no image model | Pillow |

### 💹 Finance
| Skill | Description | Requires |
|-------|-------------|----------|
| [FMP](finance/fmp/SKILL.md) | Real-time stock quotes, company fundamentals, income statements, ratios, screener, crypto & forex via Financial Modeling Prep | `FMP_API_KEY` |

### 🌐 Web
| Skill | Description | Requires |
|-------|-------------|----------|
| [Firecrawl](web/firecrawl/SKILL.md) | Scrape any URL to clean Markdown, web search, full-site crawl, dynamic page interaction (clicks/forms), structured JSON extraction | `FIRECRAWL_API_KEY` |

### 🔍 SEO
| Skill | Description | Requires |
|-------|-------------|----------|
| [NeuronWriter](seo/neuronwriter/SKILL.md) | Content analysis and optimization via NeuronWriter API | `NEURONWRITER_API_KEY` |
| [SEO Suite](seo/seo-suite/SKILL.md) | Full SEO toolkit ported from [claude-seo](https://github.com/AgricIDaniel/claude-seo) (MIT): 26 commands from full-site audit to GEO, local, backlinks and drift monitoring, 60+ Python tools | Python 3.11+, one-time `setup` (optional Google / Moz / DataForSEO keys) |

### 🌐 WordPress
| Skill | Description | Requires |
|-------|-------------|----------|
| [WPBakery](wordpress/wpbakery/SKILL.md) | Build WordPress pages with WPBakery shortcodes and REST API | WordPress credentials |

### 📢 Marketing
| Skill | Description | Requires |
|-------|-------------|----------|
| [Hermes Tweet](marketing/hermes-tweet/SKILL.md) | Search X/Twitter, read replies, monitor accounts, export followers, and gate approved X actions through the native Hermes Tweet plugin | `XQUIK_API_KEY` |
| [Waitlister](marketing/waitlister/SKILL.md) | Manage waitlists via Waitlister.me API | `WAITLISTER_API_KEY` |

## Quick Start

```bash
# Copy a skill to your Hermes installation
cp -r finance/fmp ~/.hermes/skills/finance/

# Add required env vars
echo "FMP_API_KEY=your_key_here" >> ~/.hermes/.env

# Restart Hermes gateway
hermes gateway restart
```

Then ask Hermes naturally:
- *"What's the current price of Apple stock?"*
- *"Scrape https://example.com and summarize it"*
- *"Scan this project for leaked secrets before I commit"*

## Contributing

New skills, fixes, tests and "this skill no longer works" reports are all welcome. Start with [CONTRIBUTING.md](CONTRIBUTING.md) and the [skill template](docs/skill-template.md).

In short, a skill should:
- Use environment variables for all credentials (never hardcode keys)
- Say clearly when to use it, and what it does not do
- Pass `python3 tools/validate_skills.py`, the same check that runs in CI

Found a security problem? See [SECURITY.md](SECURITY.md).

## How this library is maintained

Part of the catalogue is drafted by a scheduled job that proposes one skill a day through a pull request. Every skill passes the validator (structure, secrets, syntax) before it is merged. Fixes and skills from people who use them in real work take priority over that job.

Each new skill also gets a short write-up on [dev.to/robinberaud](https://dev.to/robinberaud).

## License

[MIT](LICENSE). The `seo/seo-suite` skill is a port of [claude-seo](https://github.com/AgricIDaniel/claude-seo) and keeps the MIT licence of its original author in its own folder.
