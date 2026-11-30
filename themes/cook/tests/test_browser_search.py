"""C7 — 홈 검색 · 태그 필터: 실제 브라우저에서 보이는 카드를 단정한다."""
import unittest

from playwright.sync_api import sync_playwright

from browser_harness import Site


class SearchFilterTest(unittest.TestCase):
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

    def setUp(self):
        self.page = self.browser.new_page()
        self.page.goto(self.site.base)
        self.page.wait_for_selector(".search:not([hidden])")

    def tearDown(self):
        self.page.close()

    def visible_titles(self):
        return self.page.eval_on_selector_all(
            ".recipe-card .card-title, .feature h1",
            "els => els.filter(e => e.offsetParent !== null).map(e => e.textContent.trim()).sort()")

    def test_default_shows_all_recipes(self):
        self.assertEqual(self.visible_titles(), ["계란말이", "김치볶음밥"])

    def test_ingredient_search_shows_only_matches(self):
        self.page.fill(".search-input", "당근")
        self.assertEqual(self.visible_titles(), ["계란말이"])
        self.page.fill(".search-input", "신 김치")  # 공백 무시
        self.assertEqual(self.visible_titles(), ["김치볶음밥"])

    def test_title_search_and_no_result_message(self):
        self.page.fill(".search-input", "계란말이")
        self.assertEqual(self.visible_titles(), ["계란말이"])
        self.page.fill(".search-input", "스테이크")
        self.assertEqual(self.visible_titles(), [])
        self.assertIn("맞는 레시피가 없어요", self.page.text_content(".search-status"))

    def test_tag_chip_filters_and_toggles_off(self):
        chip = self.page.locator(".tag-chip[data-tag='반찬']")
        chip.click()
        self.assertEqual(chip.get_attribute("aria-pressed"), "true")
        self.assertEqual(self.visible_titles(), ["계란말이"])
        chip.click()
        self.assertEqual(chip.get_attribute("aria-pressed"), "false")
        self.assertEqual(self.visible_titles(), ["계란말이", "김치볶음밥"])

    def test_clearing_search_restores_default_home(self):
        self.page.fill(".search-input", "당근")
        self.assertFalse(self.page.locator(".feature").is_visible())
        self.page.fill(".search-input", "")
        self.assertTrue(self.page.locator(".feature").is_visible())
        self.assertEqual(self.visible_titles(), ["계란말이", "김치볶음밥"])


if __name__ == "__main__":
    unittest.main()
