"""C5 — 다크모드·반응형: 실제 브라우저에서 가로 스크롤·명암비·다크 배경 휘도를 단정한다."""
import unittest

from playwright.sync_api import sync_playwright

from browser_harness import Site, contrast, luminance, parse_rgb

PAGES = ["", "recipes/kimchi-fried-rice/"]
WIDTHS = [390, 1280]
SCHEMES = ["light", "dark"]
# 보조 텍스트: 레시피 페이지는 리드 문단, 홈은 카드 설명
MUTED = ".lede, .recipe-card p"


class BrowserLayoutTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.site = Site().__enter__()
        cls.pw = sync_playwright().start()
        cls.browser = cls.pw.chromium.launch()

    @classmethod
    def tearDownClass(cls):
        cls.browser.close()
        cls.pw.stop()
        cls.site.__exit__(None, None, None)

    def measure(self, path, width, scheme):
        page = self.browser.new_page(viewport={"width": width, "height": 900}, color_scheme=scheme)
        try:
            page.goto(self.site.base + path)
            return page.evaluate("""(sel) => {
                const cs = (el) => getComputedStyle(el);
                const muted = document.querySelector(sel);
                return {
                    scrollWidth: document.documentElement.scrollWidth,
                    innerWidth: window.innerWidth,
                    bg: cs(document.body).backgroundColor,
                    fg: cs(document.body).color,
                    muted: muted ? cs(muted).color : null,
                    stylesheets: document.styleSheets.length,
                };
            }""", MUTED)
        finally:
            page.close()

    def test_matrix(self):
        for path in PAGES:
            for width in WIDTHS:
                for scheme in SCHEMES:
                    with self.subTest(path=path or "home", width=width, scheme=scheme):
                        m = self.measure(path, width, scheme)
                        self.assertGreaterEqual(m["stylesheets"], 1, "stylesheet not loaded")
                        self.assertLessEqual(m["scrollWidth"], m["innerWidth"], "horizontal scroll")
                        bg, fg = parse_rgb(m["bg"]), parse_rgb(m["fg"])
                        self.assertGreaterEqual(contrast(fg, bg), 4.5, f"body {m['fg']} on {m['bg']}")
                        self.assertIsNotNone(m["muted"], "muted text element missing")
                        self.assertGreaterEqual(contrast(parse_rgb(m["muted"]), bg), 4.5,
                                                f"muted {m['muted']} on {m['bg']}")
                        if scheme == "dark":
                            self.assertLess(luminance(bg), 0.15, f"dark bg {m['bg']}")
                        else:
                            self.assertGreater(luminance(bg), 0.5, f"light bg {m['bg']}")


if __name__ == "__main__":
    unittest.main()
