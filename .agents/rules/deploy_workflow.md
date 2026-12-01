# Deploy Workflow Rule — cook.gyuha.com

A prompt that is exactly "배포" triggers the `UserPromptSubmit` hook in `.claude/settings.json`, which runs `task deploy` before Claude sees the prompt and injects the result. Claude then only reports it (step 4); if the hook output shows a failure, report the failing check instead of retrying blindly.

For other deployment requests (e.g. "배포해줘", or when unposted URLs are in the conversation):
1. **Content check**: If the conversation has recipe URLs that are not yet posts, create them with the `recipe-from-url` skill under `content/recipes/` (never `content/post/`).
2. **Publish**: Set `draft = false` only on the posts the user asked to publish in this conversation; leave other drafts as they are.
3. **Build & deploy**: Run `task deploy -- "<commit message>"`. It runs the build and recipe schema validation without tests or source re-fetching; then it commits recipe changes and modified tracked files and pushes `main`. Run `task check:recipes` separately when source grounding needs to be checked. GitHub Actions (`.github/workflows/hugo.yml`) builds with `hugo.toml`'s `baseURL` and deploys to GitHub Pages. Confirm the run with `gh run watch`.
4. **Report**: Give the run result and clickable links to the newly published posts on `https://cook.gyuha.com/recipes/<slug>/`.

Never commit secrets or `.claude/settings.local.json`. If a `task deploy` check fails, stop and report instead of pushing.
