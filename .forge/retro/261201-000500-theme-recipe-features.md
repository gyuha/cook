<!-- auto-retro: fg-loop -->
# 2026-11-30 — 레시피 페이지 기능 (인분 조절 · 체크 저장 · 조리 모드)

## Plan vs actual
- What went as planned: 세 기능 + 브라우저 테스트.
- Divergences: amount 내 모든 수치 조정 + 계량 단위 소수 표기로 확장.

## Learnings
- Do differently next time: 분량 스케일링은 "선행 수치" 만이 아니라 괄호 속 중량까지 함께 바꿔야 모순이 없다. 그램·ml 은 분수가 아니라 소수로 — 브라우저 테스트가 놓치는 표기 문제는 순수 함수만 떼어 node 로 경계값을 찍어보면 빨리 잡힌다(지속 테스트로 승격 후보).

## Doc updates
- CONTEXT.md promotion: 미검토 (auto retro)
- ADR added: 미검토 (auto retro)
