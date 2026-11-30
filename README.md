# cook
요리법

## 로컬 미리보기

`hugo server -D` 를 실행하면 http://localhost:1313/ 에서 확인할 수 있습니다. 테마만 확인하려면 `hugo server --contentDir themes/cook/exampleSite/content` 를 사용하세요.

## GitHub Pages 배포

main 브랜치에 푸시하면 `.github/workflows/hugo.yml` 이 Hugo 로 빌드해 배포합니다. 주소는 https://cook.gyuha.com/ 입니다.

- 저장소 Pages 설정: Source = GitHub Actions, Custom domain = `cook.gyuha.com` (Actions 배포라 `CNAME` 파일은 필요 없습니다).
- DNS(Cloudflare): `cook` CNAME → `gyuha.github.io`. GitHub 가 HTTPS 인증서를 발급할 수 있도록 프록시는 끄고(DNS only) 두는 것을 권장합니다.
- 공개 전 점검은 `task check`.

## 레시피 추가

Claude Code 에서 YouTube·Instagram·TikTok·X·Threads 등의 URL 을 붙여 넣으면 `recipe-from-url` 스킬이 `content/recipes/` 아래에 레시피 포스트를 만듭니다. 직접 만들 때는 `hugo new recipes/<이름>.md` 를 사용합니다.
