<!-- auto-retro: fg-loop -->
# 2026-11-30 — recipe-from-url 스킬 — YouTube/SNS URL 로 레시피 포스트 생성

## Plan vs actual
- What went as planned: 스크립트·테스트·SKILL.md 계획대로.
- Divergences: draft=true 규칙 추가, SNS 라이브 수집 미검증.

## Learnings
- Do differently next time: 스킬의 LLM 행동(레시피 추출 품질·무날조 규칙 준수)은 기계 검증이 불가능하다 — 결정적 부분(분류·자막 정리·스키마 검증)만 테스트로 고정했고, 추출 품질은 실제 URL 로 사람이 한 번 확인해야 한다.

## Doc updates
- CONTEXT.md promotion: 미검토 (auto retro)
- ADR added: 미검토 (auto retro)
