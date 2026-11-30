<!-- auto-retro: fg-loop -->
# 2026-11-30 — SNS 수집 실검증 + 플랫폼 매트릭스

## Plan vs actual
- What went as planned: 매트릭스와 라이브 재검증 스크립트.
- Divergences: yt-dlp 단독으로는 3/4 실패 → 로그인 없는 공개 대체 경로를 fetch_source 에 내장.

## Learnings
- Do differently next time: yt-dlp 는 "영상" 추출기라 텍스트 게시물(X 텍스트 트윗, Threads)에는 원래 맞지 않는다 — SNS 레시피는 대부분 캡션에 있으므로 캡션 경로(oEmbed / og:description)를 1순위로 고려할 것. 접근 방식을 고를 때 UA 위장은 권한 정책에 걸린다 — 정직한 UA 로 되는지 먼저 확인.
- 표본 게시물 자체가 레시피를 담고 있는지는 수집 성공과 별개 — Instagram 표본은 캡션이 해시태그뿐이라, 실제 레시피 캡션으로 E2E 를 한 번 더 확인할 가치가 있다.

## Doc updates
- CONTEXT.md promotion: 미검토 (auto retro)
- ADR added: 미검토 (auto retro)
