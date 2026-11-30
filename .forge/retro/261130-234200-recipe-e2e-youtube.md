<!-- auto-retro: fg-loop -->
# 2026-11-30 — recipe-from-url 실제 YouTube URL E2E + 근거 검증 + 썸네일

## Plan vs actual
- What went as planned: check_grounding 도입, 실제 영상 2편 포스트, 썸네일 image.
- Divergences: 미래 날짜로 페이지 미생성 버그 발견·수정, 인분/시간 추정 규칙 추가, _index.md SKIP.

## Learnings
- Do differently next time: Hugo 는 미래 date 페이지를 조용히 건너뛴다(빌드는 exit 0, WARN 도 없음) — "빌드 성공" 이 아니라 "출력에 해당 페이지가 존재" 를 단정해야 잡힌다. 생성형 스킬은 date 를 현재 시각 이하로 강제하는 검증이 필요하다.
- 스키마 필수 필드(시간·인분)와 무날조 규칙이 충돌할 수 있다 — 실제 URL E2E 를 돌려야 드러나는 명세 공백.

## Doc updates
- CONTEXT.md promotion: 미검토 (auto retro)
- ADR added: 미검토 (auto retro)
