# AGENTS.md

## Repository Overview
- Hugo recipe blog published at https://cook.gyuha.com/ (GitHub Pages, custom domain, Cloudflare in front).
- Theme: `themes/cook` (in this repo, not a submodule). Editorial layout, dependency-free JS, system fonts only.
- Content: `content/recipes/*.md` — one recipe per file, TOML frontmatter (`+++`).
- Recipes are created from YouTube / Instagram / TikTok / X / Threads / web URLs by the `recipe-from-url` skill (`.agents/skills/recipe-from-url/`).
- Authority files: `hugo.toml`, `Taskfile.yml`, `.github/workflows/hugo.yml`, `.agents/skills/recipe-from-url/SKILL.md`, `README.md`.

## Commands (source of truth: `Taskfile.yml`)
- `task serve` — local preview with drafts (http://localhost:1313/)
- `task serve:example` — preview the theme with `themes/cook/exampleSite/content`
- `task build` — production build to `public/` (same flags as CI)
- `task new -- <slug>` — new recipe file from `archetypes/recipes.md`
- `task test` — theme tests (incl. Playwright browser tests) + skill unit tests
- `task check:recipes` — schema validation + grounding check (network)
- `task check:recipes:schema` — schema validation only (no network)
- `task check:platforms` — live re-check of the SNS fetch matrix (network)
- `task check` — build + test + check:recipes (run before handing off)
- `task deploy -- "<message>"` — build + recipe schema validation (no tests or source re-fetch), commit, push `main`; GitHub Actions deploys. Side effect: pushes. Run only when asked.

Single tests:
- `python3 -m unittest discover -s themes/cook/tests -p 'test_theme.py'` (rendering, no browser)
- `python3 -m unittest discover -s themes/cook/tests -p 'test_browser*.py'` (Playwright: dark mode/contrast, servings scaler, search)
- `python3 -m unittest discover -s .agents/skills/recipe-from-url/scripts`

## Recipe Content Rules (`content/recipes/*.md`)
- Schema and the "never fabricate" rules live in `.agents/skills/recipe-from-url/SKILL.md`; follow it, do not restate it.
- Every post must pass `validate_recipe.py` and `check_grounding.py` (every ingredient name grounded in the source).
- `date` must not be in the future (Hugo silently skips future pages; the validator rejects them). Use the current time with `+09:00`.
- New posts are `draft = true`; publish only when the user asks.
- Write prose in Korean; always keep `source_url` and `source_platform`.

## Theme Conventions (`themes/cook`)
- Links/assets: `relURL` / `.RelPermalink` / `site.Home.RelPermalink` (tests also build under a `/cook/` subpath).
- No external fonts, CDNs or JS libraries. JS is progressive enhancement: controls render `hidden` and JS reveals them.
- Keep heading levels sequential (card titles take a `level` from `recipe-grid.html`); keep text contrast ≥ 4.5 in light and dark (browser test enforces it).
- Korean text: keep `word-break: keep-all`.
- Add or update a test in `themes/cook/tests/` with any rendering or behavior change.

## URL-Only Prompt Rule
When the prompt contains only URL lines, treat each URL as a recipe source and follow `.agents/skills/recipe-from-url/SKILL.md` (one post per URL). Do not use the blog-post skills (`youtube-to-blog-post`, `url-only-to-blog-post`) here.

## Deploy
- A prompt that is exactly `배포` triggers the `UserPromptSubmit` hook in `.claude/settings.json`, which runs `task deploy` and injects the result; report it and link the published posts (`https://cook.gyuha.com/recipes/<slug>/`). If it failed, report the failing check instead of retrying blindly.
- Details: `.agents/rules/deploy_workflow.md`.

## Safety
- Never write under `content/post/`: a `PostToolUse` hook in `.claude/settings.json` deploys a different blog when such a file is written.
- Do not commit or push unless asked (or via the `배포` hook). Never commit secrets or `.claude/settings.local.json`.
- Do not invent commands not defined in `Taskfile.yml` or the skill scripts.

## Context File Hygiene
`CLAUDE.md` is a symlink to this file — edit `AGENTS.md` only. Keep this file to always-on rules; put task procedures in skills. Prune rules when workflows change.
