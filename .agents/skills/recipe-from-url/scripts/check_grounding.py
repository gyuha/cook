#!/usr/bin/env python3
"""레시피 포스트의 재료가 원본(제목·설명·자막)에 근거가 있는지 검사한다 — 날조 방지.

사용: check_grounding.py <recipe.md> [...]
각 포스트의 source_url 을 fetch_source 로 다시 수집해, 모든 재료 name 이 원본 텍스트에
나오는지 확인한다. 종료 코드: 0 전부 근거 있음 · 1 근거 없는 재료 있음 · 2 원본 수집 실패
"""
import re
import sys
import tomllib
from pathlib import Path

from fetch_source import fetch

_SPLIT = re.compile(r"[\s()\[\]/·,]+")


def _norm(text):
    return re.sub(r"\s+", "", text or "").lower()


def grounded(name, text):
    """name 전체 또는 2자 이상 토큰 하나라도 정규화된 text 에 있으면 True."""
    source = _norm(text)
    if not source:
        return False
    if _norm(name) and _norm(name) in source:
        return True
    return any(len(tok) >= 2 and _norm(tok) in source for tok in _SPLIT.split(name or ""))


def source_text(info):
    return "\n".join(info.get(k) or "" for k in ("title", "description", "transcript"))


def ungrounded(ingredients, text):
    return [i["name"] for i in ingredients if not grounded(i.get("name", ""), text)]


def main(argv):
    if len(argv) < 2:
        print("usage: check_grounding.py <recipe.md> [...]", file=sys.stderr)
        return 64
    code = 0
    for path in argv[1:]:
        if Path(path).name == "_index.md":  # 섹션 인덱스는 레시피가 아니다
            print(f"SKIP {path}")
            continue
        fm = tomllib.loads(Path(path).read_text(encoding="utf-8").split("+++")[1])
        info = fetch(fm["source_url"])
        if "error" in info:
            print(f"UNVERIFIABLE {path}: {info['error']} {info.get('detail', '')[:200]}")
            code = max(code, 2)
            continue
        missing = ungrounded(fm.get("ingredients", []), source_text(info))
        if missing:
            print(f"UNGROUNDED {path}: {', '.join(missing)}")
            code = max(code, 1)
        else:
            print(f"OK {path} ({len(fm.get('ingredients', []))} ingredients grounded)")
    return code


if __name__ == "__main__":
    sys.exit(main(sys.argv))
