---
name: recipe-from-url
description: Turn a YouTube / Instagram / TikTok / X / Threads (or other web) URL into a Korean recipe post for the cook Hugo blog. Use when the user pastes a cooking video or social post URL and wants a recipe, or says "이 URL로 레시피 만들어줘", "영상 레시피 정리", "recipe from this video". 요리 영상·SNS 링크를 레시피 포스트(content/recipes/*.md)로 만든다.
---

# recipe-from-url

Create one recipe post under `content/recipes/` of this repository (Hugo + the `cook` theme) from a cooking video or social post URL.

## Workflow

1. **Extract the URL(s)** from the prompt. One URL → one recipe post. If several URLs are given, make one post each.
2. **Collect the source.** Run `python3 .agents/skills/recipe-from-url/scripts/fetch_source.py "<url>"`. It classifies the platform (youtube · instagram · tiktok · x · threads · web) and, via yt-dlp, returns JSON with title, description, uploader, thumbnail and a timestamp-free Korean/English transcript when subtitles exist.
   - When yt-dlp fails, `fetch_source.py` itself falls back to login-free public routes — X's official oEmbed, and the public page's `og:description` for Threads/Instagram — and marks them with `method` and a `caption-only` warning. Per-platform results and limits: [references/platforms.md](references/platforms.md) (re-check live with `python3 .agents/skills/recipe-from-url/scripts/verify_platforms.py`).
   - Exit code 2 / an `error` key (yt-dlp blocked, login wall, plain web page) → **fall back to the `insane-search` skill** (or WebFetch for ordinary pages) to read the post text, then continue with that text as the source.
3. **Judge the source.** If neither the transcript, description nor caption actually contains the recipe (ingredients and a method), **stop and tell the user** what is missing. Do not write a post.
4. **Write the post** to `content/recipes/<slug>.md` using the schema below. Slug: short English kebab-case of the dish (e.g. `kimchi-fried-rice`); if that file exists, append `-2`, `-3`… Never overwrite an existing post. Write all prose in Korean unless the user asks otherwise.
5. **Validate:** `python3 .agents/skills/recipe-from-url/scripts/validate_recipe.py content/recipes/<slug>.md` must print `OK`. Fix the post and re-run until it does.
6. **Grounding check:** `python3 .agents/skills/recipe-from-url/scripts/check_grounding.py content/recipes/<slug>.md` re-fetches `source_url` and must print `OK` — every ingredient `name` has to appear in the source's title/description/transcript. `UNGROUNDED` lists names to fix: use the wording the source actually uses (e.g. the transcript's spelling) or remove an ingredient the source never mentions. Exit 2 (`UNVERIFIABLE`, source not re-fetchable, e.g. a fallback-only SNS post) → say so in the report instead of claiming the check passed.
7. **Build check:** `hugo --gc --minify --buildDrafts --destination /tmp/cook-check` (or any scratch dir) must exit 0 with no WARN/ERROR; confirm `recipes/<slug>/index.html` exists in the output.
8. **Report** the file path, the recipe title, which ingredient amounts were marked `estimated`, and that the post is a draft awaiting review.

## Never fabricate

The post must only contain what the source says. The reader will cook from it.

- Do not invent ingredients, amounts, times, temperatures or steps that are not in the transcript/description/caption.
- If an ingredient is mentioned without an amount, set `amount = ""`. Use `estimated = true` only when you fill in a conventional amount the source did not state, and say so in the final report.
- `servings`, `prep_minutes` and `cook_minutes` are required integers, but sources often omit them. When the source does not state one, infer it conservatively from what it does say (e.g. "밥 1공기" → 1 serving; the number of steps and heat levels → minutes), and add a `tips` line saying which of them were estimated (e.g. "인분·조리 시간은 원문에 없어 재료 분량과 과정으로 추정했습니다."). Mention it in the report too.
- If the source is ambiguous (e.g. speech-to-text errors on an ingredient name), prefer leaving the amount empty and mention the ambiguity in `tips` or the report rather than guessing silently.
- Always record `source_url` and `source_platform`; never present the recipe as original work.
- New posts are `draft = true`. The user reviews and flips it to `false` to publish.

## Recipe file format (TOML frontmatter, `+++`)

```toml
+++
title = "김치볶음밥"
date = 2026-11-01T12:00:00+09:00   # the current time (`date +%Y-%m-%dT%H:%M:%S%z`) — never later: Hugo skips future-dated pages
draft = true
description = "한 줄 소개"
tags = ["한식", "볶음밥"]
servings = 2                        # integer >= 1
prep_minutes = 5                    # integer >= 0
cook_minutes = 10                   # integer >= 0
ingredients = [
  { name = "밥", amount = "2공기" },
  { name = "참기름", amount = "1큰술", estimated = true },
]
steps = [
  "김치와 대파를 잘게 썬다.",
  "팬에 볶는다.",
]
tips = ["선택 사항: 문자열 배열"]
source_url = "https://…"            # http(s), required
source_platform = "youtube"         # youtube|instagram|tiktok|x|threads|web
image = "https://i.ytimg.com/…"     # the `thumbnail` URL fetch_source returned; omit when it returned none
+++
```

The `cook` theme renders ingredients as a checklist and steps as a numbered list, so keep one ingredient per table and one action per step.

## Rules

- Write only under `content/recipes/`. **Never** write under `content/post/`: the repository's `.claude/settings.json` has a hook that runs a deploy for another blog when a file under `content/post/` is written.
- Do not commit, push, or deploy unless the user asks. Publishing is: review → set `draft = false` → commit/push (the GitHub Actions workflow deploys).
- Do not modify other skills or `.claude/settings.json`.
