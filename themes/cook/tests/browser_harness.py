"""브라우저 테스트 공용: exampleSite 를 /cook/ 서브패스로 빌드해 로컬 HTTP 로 서빙한다."""
import functools
import http.server
import re
import subprocess
import tempfile
import threading
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
EXAMPLE = ROOT / "themes/cook/exampleSite/content"


class Site:
    def __enter__(self):
        self._tmp = tempfile.TemporaryDirectory()
        root = Path(self._tmp.name)
        handler = functools.partial(_QuietHandler, directory=str(root))
        self.server = http.server.ThreadingHTTPServer(("127.0.0.1", 0), handler)
        port = self.server.server_address[1]
        self.base = f"http://127.0.0.1:{port}/cook/"
        proc = subprocess.run(
            ["hugo", "--source", str(ROOT), "--contentDir", str(EXAMPLE), "--baseURL", self.base,
             "--destination", str(root / "cook"), "--gc", "--minify"],
            capture_output=True, text=True,
        )
        if proc.returncode != 0:
            raise RuntimeError(proc.stderr + proc.stdout)
        threading.Thread(target=self.server.serve_forever, daemon=True).start()
        return self

    def __exit__(self, *exc):
        self.server.shutdown()
        self._tmp.cleanup()


class _QuietHandler(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *args):
        pass


def _channel(c):
    c /= 255
    return c / 12.92 if c <= 0.03928 else ((c + 0.055) / 1.055) ** 2.4


def parse_rgb(css):
    nums = [float(n) for n in re.findall(r"[\d.]+", css)[:3]]
    return tuple(nums)


def luminance(rgb):
    r, g, b = (_channel(c) for c in rgb)
    return 0.2126 * r + 0.7152 * g + 0.0722 * b


def contrast(a, b):
    la, lb = sorted((luminance(a), luminance(b)), reverse=True)
    return (la + 0.05) / (lb + 0.05)
