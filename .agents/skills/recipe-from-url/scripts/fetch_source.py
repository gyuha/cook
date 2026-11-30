#!/usr/bin/env python3
"""URL 분류 + yt-dlp 로 레시피 출처(제목·설명·자막)를 수집해 JSON 으로 출력한다.

사용: fetch_source.py <url>
종료 코드: 0 성공 · 2 수집 실패/미지원(JSON 의 "error" 참고 → SKILL.md 의 폴백 사용)
"""
import html
import json
import re
import subprocess
import sys
import urllib.request
from urllib.parse import quote, urlparse

UA = "cook-recipe-fetcher/1.0 (+https://gyuha.github.io/cook/)"


def classify_url(url):
    """플랫폼 이름을 돌려준다: youtube|instagram|tiktok|x|threads|web. http(s) 가 아니면 ValueError."""
    parsed = urlparse((url or "").strip())
    if parsed.scheme not in ("http", "https") or not parsed.hostname:
        raise ValueError(f"not an http(s) URL: {url!r}")
    host = parsed.hostname.lower()
    if host.startswith("www."):
        host = host[4:]
    if host in ("youtube.com", "m.youtube.com", "music.youtube.com", "youtu.be"):
        return "youtube"
    if host == "instagram.com" or host.endswith(".instagram.com"):
        return "instagram"
    if host == "tiktok.com" or host.endswith(".tiktok.com"):
        return "tiktok"
    if host in ("x.com", "twitter.com", "mobile.twitter.com"):
        return "x"
    if host in ("threads.net", "threads.com"):
        return "threads"
    return "web"


_TS = re.compile(r"^\d{1,2}:\d{2}(:\d{2})?[.,]\d{3}\s+-->\s+")
_TAG = re.compile(r"<[^>]+>")


def vtt_to_text(vtt):
    """WebVTT 를 타임스탬프·태그 없는 평문으로 바꾼다(자동 자막의 연속 중복 줄 제거)."""
    lines = []
    for raw in vtt.splitlines():
        line = raw.strip()
        if not line or line == "WEBVTT" or _TS.match(line):
            continue
        if line.startswith(("NOTE", "Kind:", "Language:")) or line.isdigit():
            continue
        line = _TAG.sub("", line).strip()
        if line and (not lines or lines[-1] != line):
            lines.append(line)
    return "\n".join(lines)


# 원어 한국어 → 한국어(번역) → 원어 영어 → 영어. 알파벳순이면 en 이 ko 보다 먼저 잡힌다.
_LANG_PREF = ("ko-orig", "ko", "en-orig", "en")


def _lang_rank(lang):
    for i, pref in enumerate(_LANG_PREF):
        if lang == pref or lang.startswith(pref + "-"):
            return i
    return len(_LANG_PREF) if lang.startswith(("ko", "en")) else None


def _pick_subtitle(info):
    for pool in ("subtitles", "automatic_captions"):
        tracks = info.get(pool) or {}
        ranked = sorted((r, lang) for lang in tracks if (r := _lang_rank(lang)) is not None)
        for _, lang in ranked:
            for fmt in tracks[lang]:
                if fmt.get("ext") == "vtt" and fmt.get("url"):
                    return lang, fmt["url"]
    return None, None


_OG = re.compile(r'<meta[^>]+(?:property="og:description"|name="description")[^>]+content="([^"]*)"', re.I)


def og_description(page):
    """HTML 의 og:description(없으면 description) 내용을 돌려준다. 없으면 None."""
    m = _OG.search(page or "")
    return html.unescape(m.group(1)).strip() if m else None


def oembed_text(data):
    """X oEmbed JSON 의 html(blockquote)에서 트윗 본문만 평문으로 꺼낸다."""
    body = re.sub(r"&mdash;.*$", "", data.get("html") or "", flags=re.S)
    text = html.unescape(re.sub(r"<[^>]+>", " ", body))
    return re.sub(r"\s+", " ", text).strip()


def _get(url):
    req = urllib.request.Request(url, headers={"User-Agent": UA})
    with urllib.request.urlopen(req, timeout=30) as resp:
        return resp.read().decode("utf-8", "replace")


def fallback(platform, url):
    """로그인 없이 쓸 수 있는 공개 경로: X 는 공식 oEmbed, Threads·Instagram 은 공개 페이지 og:description."""
    if platform == "x":
        data = json.loads(_get("https://publish.twitter.com/oembed?omit_script=1&url=" + quote(url, safe="")))
        text, uploader, method = oembed_text(data), data.get("author_name"), "oembed"
    elif platform in ("threads", "instagram"):
        text, uploader, method = og_description(_get(url)), None, "og-meta"
    else:
        return None
    if not text:
        return None
    return {"platform": platform, "source_url": url, "method": method, "title": None,
            "description": text, "uploader": uploader, "thumbnail": None, "duration": None,
            "transcript": None, "transcript_lang": None,
            "warnings": ["caption-only: 자막 없음, 게시물 본문만 수집"]}


def fetch(url):
    platform = classify_url(url)
    if platform == "web":
        return {"platform": platform, "source_url": url, "error": "unsupported-by-fetch_source",
                "hint": "일반 웹페이지는 insane-search 스킬 또는 WebFetch 로 읽는다"}
    proc = subprocess.run(
        ["yt-dlp", "--dump-single-json", "--skip-download", "--no-playlist", "--no-warnings", url],
        capture_output=True, text=True, timeout=120,
    )
    if proc.returncode != 0:
        detail = proc.stderr.strip()[-500:]
        try:
            result = fallback(platform, url)
        except Exception as exc:
            result, detail = None, f"{detail} | fallback-failed: {exc}"
        if result:
            result["warnings"].append("yt-dlp-failed: " + detail.splitlines()[-1][:200])
            return result
        return {"platform": platform, "source_url": url, "error": "yt-dlp-failed",
                "detail": detail,
                "hint": "insane-search 스킬로 폴백한다"}
    info = json.loads(proc.stdout)
    result = {
        "platform": platform, "source_url": url,
        "title": info.get("title"), "description": info.get("description"),
        "uploader": info.get("uploader"), "thumbnail": info.get("thumbnail"),
        "duration": info.get("duration"), "method": "yt-dlp", "transcript": None, "transcript_lang": None, "warnings": [],
    }
    lang, sub_url = _pick_subtitle(info)
    if sub_url:
        try:
            with urllib.request.urlopen(sub_url, timeout=60) as resp:
                result["transcript"] = vtt_to_text(resp.read().decode("utf-8", "replace"))
                result["transcript_lang"] = lang
        except Exception as exc:  # 자막이 없어도 설명/캡션으로 진행할 수 있다
            result["warnings"].append(f"subtitle-download-failed: {exc}")
    else:
        result["warnings"].append("no-ko-or-en-subtitles")
    return result


def main(argv):
    if len(argv) != 2:
        print("usage: fetch_source.py <url>", file=sys.stderr)
        return 64
    try:
        result = fetch(argv[1])
    except ValueError as exc:
        result = {"error": "invalid-url", "detail": str(exc)}
    except Exception as exc:
        result = {"error": "fetch-failed", "detail": str(exc), "hint": "insane-search 스킬로 폴백한다"}
    print(json.dumps(result, ensure_ascii=False, indent=2))
    return 2 if "error" in result else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
