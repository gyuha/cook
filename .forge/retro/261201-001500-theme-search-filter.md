<!-- auto-retro: fg-loop -->
# 2026-11-30 — 홈 검색 + 태그 필터

## Plan vs actual
- What went as planned: 두 슬라이스 계획대로.
- Divergences: 없음.

## Learnings
- Do differently next time: Playwright 풀페이지 스크린샷은 lazy 이미지가 로드되기 전에 찍힐 수 있다 — 빈 썸네일을 보면 버그로 단정하기 전에 img.complete/naturalWidth 를 측정할 것. 홈 outputs(JSON) 는 사이트 설정에 있어 테마 단독 사용자에게는 검색이 꺼진다는 점을 README 에 남길 가치가 있다.

## Doc updates
- CONTEXT.md promotion: 미검토 (auto retro)
- ADR added: 미검토 (auto retro)
