# 플랫폼별 수집 매트릭스

`scripts/fetch_source.py` 로 로그인 없이 실제 공개 요리 게시물을 수집해 본 결과입니다. `scripts/verify_platforms.py` 가 이 표를 읽어 라이브로 다시 실행하고, 표와 실제 결과가 다르면 실패합니다(ok 행: exit 0 · 기록한 방법과 같음 · 본문 30자 이상 / blocked 행: exit 2 · 한계 칸이 비어 있지 않음).

| platform | url | method | status | checked | limit |
|---|---|---|---|---|---|
| instagram | https://www.instagram.com/reel/C8RHaM5SxK3/ | og-meta | ok | 2026-11-30 | yt-dlp 는 로그인 요구로 실패 → 공개 페이지 og:description(캡션) 사용. 캡션만 얻고 영상 음성·자막은 없음. 이 표본은 캡션이 해시태그뿐이라 레시피는 없음 — 캡션에 재료가 없으면 SKILL.md 3단계대로 중단 |
| tiktok | https://www.tiktok.com/@_cookim_/video/7414149720756555025 | yt-dlp | ok | 2026-11-30 | 캡션(설명) 수집. 자막은 대개 없음(no-ko-or-en-subtitles) |
| x | https://x.com/marionskitchen/status/1595312441990209537 | oembed | ok | 2026-11-30 | 영상 없는 트윗은 yt-dlp 실패 → 공식 공개 oEmbed(publish.twitter.com)로 본문 수집. 이 표본은 레시피 대신 블로그 링크만 있음 — 링크된 페이지는 WebFetch 로 따로 읽어야 함 |
| threads | https://www.threads.com/@leeyhjfd/post/Dad3Rbsk1wg | og-meta | ok | 2026-11-30 | yt-dlp 미지원 URL → 공개 페이지 og:description 사용. og 설명은 길면 잘리므로 긴 레시피는 일부만 수집될 수 있음 |

## 대체 경로 정책
- 로그인 쿠키·계정은 쓰지 않습니다. User-Agent 는 이 도구 이름(`cook-recipe-fetcher/1.0`)을 그대로 밝힙니다.
- 대체 경로로 얻은 결과는 `method` 와 `warnings`(`caption-only`, `yt-dlp-failed: …`)에 출처를 남깁니다.
- 위 경로마저 실패하면 `insane-search` 스킬로 넘어가거나, 사용자에게 캡션 텍스트를 붙여 달라고 요청합니다.
