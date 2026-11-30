#!/usr/bin/env python3
"""references/platforms.md 의 매트릭스를 라이브로 재검증한다. 표와 실제 수집 결과가 다르면 exit 1."""
import json
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
MATRIX = HERE.parent / "references/platforms.md"
REQUIRED = {"instagram", "tiktok", "x", "threads"}
MIN_TEXT = 30


def parse_matrix(text):
    rows = []
    for line in text.splitlines():
        cells = [c.strip() for c in line.strip().strip("|").split("|")]
        if len(cells) == 6 and cells[0] not in ("platform", "") and not set(cells[0]) <= set("-:"):
            rows.append(dict(zip(("platform", "url", "method", "status", "checked", "limit"), cells)))
    return rows


def check_row(row, code, data):
    """오류 문자열 목록(빈 목록이면 표와 실제가 일치)."""
    text = (data.get("description") or "") + (data.get("transcript") or "")
    if row["status"] == "ok":
        errs = []
        if code != 0:
            errs.append(f"표는 ok 인데 exit {code} ({data.get('error')})")
        elif data.get("method") != row["method"]:
            errs.append(f"방법 불일치: 표 {row['method']} / 실제 {data.get('method')}")
        elif len(text) < MIN_TEXT:
            errs.append(f"본문 {len(text)}자 < {MIN_TEXT}")
        return errs
    if row["status"] == "blocked":
        errs = [] if code == 2 else [f"표는 blocked 인데 exit {code} — 실제로는 수집됨"]
        return errs + ([] if row["limit"] else ["blocked 행의 한계 칸이 비어 있음"])
    return [f"알 수 없는 상태 {row['status']!r}"]


def main():
    rows = parse_matrix(MATRIX.read_text(encoding="utf-8"))
    missing = REQUIRED - {r["platform"] for r in rows}
    failed = bool(missing)
    if missing:
        print(f"MISSING {sorted(missing)}")
    for row in rows:
        proc = subprocess.run([sys.executable, str(HERE / "fetch_source.py"), row["url"]],
                              capture_output=True, text=True, timeout=300)
        data = json.loads(proc.stdout or "{}")
        errs = check_row(row, proc.returncode, data)
        failed |= bool(errs)
        print(("FAIL " if errs else "OK   ") + f"{row['platform']:<9} {row['status']:<7} "
              + ("; ".join(errs) if errs else f"{data.get('method', '-')} {len((data.get('description') or '') + (data.get('transcript') or ''))}자"))
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
