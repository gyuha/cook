# Deploy Workflow Rule — cook.gyuha.com

When the user inputs "배포" (or requests deployment) in this repository:
1. **Content check**: If the conversation has recipe URLs that are not yet posts, create them with the `recipe-from-url` skill under `content/recipes/` (never `content/post/`).
2. **Publish**: Set `draft = false` only on the posts the user asked to publish in this conversation; leave other drafts as they are.
3. **Build & deploy**: Run `task deploy -- "<commit message>"`. It runs `task check` (build, theme/skill tests, recipe validation + grounding), commits recipe changes and modified tracked files, and pushes `main`. GitHub Actions (`.github/workflows/hugo.yml`) builds with `hugo.toml`'s `baseURL` and deploys to GitHub Pages. Confirm the run with `gh run watch`.
4. **Report**: Give the run result and clickable links to the newly published posts on `https://cook.gyuha.com/recipes/<slug>/`.

Never commit secrets or `.claude/settings.local.json`. If `task check` fails, stop and report instead of pushing.
