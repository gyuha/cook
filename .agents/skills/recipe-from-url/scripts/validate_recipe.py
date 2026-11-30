#!/usr/bin/env python3
"""레시피 포스트(TOML frontmatter)가 cook 테마 스키마를 만족하는지 검증한다.

사용: validate_recipe.py <recipe.md> [...]   (오류가 있으면 종료 코드 1)
"""
import datetime as dt
import sys
import tomllib
from pathlib import Path

PLATFORMS = {"youtube", "instagram", "tiktok", "x", "threads", "web"}


def _is_int(v, minimum):
    return isinstance(v, int) and not isinstance(v, bool) and v >= minimum


def _is_future(value, now=None):
    now = now or dt.datetime.now(dt.timezone.utc)
    if isinstance(value, dt.datetime):
        if value.tzinfo is None:
            value = value.replace(tzinfo=now.astimezone().tzinfo)
        return value > now
    if isinstance(value, dt.date):
        return value > now.astimezone().date()
    return False


def validate(path):
    """오류 문자열 목록을 돌려준다(빈 목록이면 통과)."""
    text = Path(path).read_text(encoding="utf-8")
    parts = text.split("+++")
    if not text.lstrip().startswith("+++") or len(parts) < 3:
        return ["TOML frontmatter(+++ … +++)가 없다"]
    try:
        fm = tomllib.loads(parts[1])
    except tomllib.TOMLDecodeError as exc:
        return [f"TOML 파싱 실패: {exc}"]

    errors = []
    if not (isinstance(fm.get("title"), str) and fm["title"].strip()):
        errors.append("title: 비어 있지 않은 문자열이어야 한다")
    if "date" not in fm:
        errors.append("date: 필수")
    elif _is_future(fm["date"]):
        errors.append("date: 미래 시각이면 Hugo 가 페이지를 만들지 않는다(현재 시각 이하로)")
    if not _is_int(fm.get("servings"), 1):
        errors.append("servings: 1 이상의 정수여야 한다")
    for key in ("prep_minutes", "cook_minutes"):
        if not _is_int(fm.get(key), 0):
            errors.append(f"{key}: 0 이상의 정수여야 한다")
    if "draft" in fm and not isinstance(fm["draft"], bool):
        errors.append("draft: bool 이어야 한다")
    if "description" in fm and not isinstance(fm["description"], str):
        errors.append("description: 문자열이어야 한다")
    for key in ("tags", "tips"):
        if key in fm and not (isinstance(fm[key], list) and all(isinstance(x, str) for x in fm[key])):
            errors.append(f"{key}: 문자열 배열이어야 한다")

    ingredients = fm.get("ingredients")
    if not (isinstance(ingredients, list) and ingredients):
        errors.append("ingredients: 1개 이상 필요하다")
    else:
        for i, ing in enumerate(ingredients, 1):
            if not isinstance(ing, dict):
                errors.append(f"ingredients[{i}]: 표(table)여야 한다")
                continue
            if not (isinstance(ing.get("name"), str) and ing["name"].strip()):
                errors.append(f"ingredients[{i}].name: 필수")
            if not isinstance(ing.get("amount"), str):
                errors.append(f"ingredients[{i}].amount: 문자열이어야 한다(모르면 \"\")")
            if "estimated" in ing and not isinstance(ing["estimated"], bool):
                errors.append(f"ingredients[{i}].estimated: bool 이어야 한다")

    steps = fm.get("steps")
    if not (isinstance(steps, list) and steps and all(isinstance(s, str) and s.strip() for s in steps)):
        errors.append("steps: 비어 있지 않은 문자열 1개 이상이 필요하다")

    src = fm.get("source_url")
    if not (isinstance(src, str) and src.startswith(("http://", "https://"))):
        errors.append("source_url: http(s) URL 이 필요하다")
    if fm.get("source_platform") not in PLATFORMS:
        errors.append(f"source_platform: {sorted(PLATFORMS)} 중 하나여야 한다")
    return errors


def main(argv):
    if len(argv) < 2:
        print("usage: validate_recipe.py <recipe.md> [...]", file=sys.stderr)
        return 64
    failed = False
    for path in argv[1:]:
        if Path(path).name == "_index.md":  # 섹션 인덱스는 레시피가 아니다
            print(f"SKIP {path}")
            continue
        errors = validate(path)
        if errors:
            failed = True
            for e in errors:
                print(f"ERROR {path}: {e}")
        else:
            print(f"OK {path}")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
