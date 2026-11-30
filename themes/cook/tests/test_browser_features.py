"""C6 — 레시피 기능: 인분 조절 · 재료 체크 저장 · 조리 모드를 실제 브라우저에서 단정한다."""
import unittest

from playwright.sync_api import sync_playwright

from browser_harness import Site


class RecipeFeaturesTest(unittest.TestCase):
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
        self.ctx = self.browser.new_context()
        self.page = self.ctx.new_page()

    def tearDown(self):
        self.ctx.close()

    def open(self, slug):
        self.page.goto(f"{self.site.base}recipes/{slug}/")

    def amounts(self):
        return self.page.eval_on_selector_all(".ingredient .amount-value", "els => els.map(e => e.textContent)")

    def test_doubling_servings_doubles_numeric_amounts(self):
        self.open("kimchi-fried-rice")  # servings = 2
        before = self.amounts()
        self.assertIn("2공기", before)
        self.assertIn("1/2큰술", before)
        plus = self.page.locator(".servings-tools [data-step='1']")
        plus.click()
        plus.click()
        self.assertEqual(self.page.text_content(".servings-value"), "4")
        after = self.amounts()
        self.assertEqual(after[before.index("2공기")], "4공기")
        self.assertEqual(after[before.index("1/2큰술")], "1큰술")
        self.assertEqual(after[before.index("1컵")], "2컵")

    def test_non_numeric_amounts_unchanged(self):
        self.open("egg-roll")  # servings = 3
        before = self.amounts()
        self.page.locator(".servings-tools [data-step='1']").click()
        after = self.amounts()
        self.assertEqual(after[before.index("약간")], "약간")
        self.assertEqual(after[before.index("")], "")
        self.assertEqual(self.page.text_content(".servings-value"), "4")

    def test_servings_never_below_one(self):
        self.open("egg-roll")
        minus = self.page.locator(".servings-tools [data-step='-1']")
        for _ in range(5):
            minus.click()
        self.assertEqual(self.page.text_content(".servings-value"), "1")

    def test_checked_ingredients_survive_reload(self):
        self.open("kimchi-fried-rice")
        boxes = self.page.locator(".ingredient input[type=checkbox]")
        boxes.nth(1).check()
        self.page.reload()
        boxes = self.page.locator(".ingredient input[type=checkbox]")
        self.assertTrue(boxes.nth(1).is_checked())
        self.assertFalse(boxes.nth(0).is_checked())
        self.open("egg-roll")  # 페이지마다 따로 저장
        self.assertFalse(self.page.locator(".ingredient input[type=checkbox]").nth(1).is_checked())

    def test_cook_mode_toggles_aria_pressed(self):
        self.open("kimchi-fried-rice")
        button = self.page.locator(".cook-mode-toggle")
        self.assertTrue(button.is_visible())
        self.assertEqual(button.get_attribute("aria-pressed"), "false")
        button.click()
        self.assertEqual(button.get_attribute("aria-pressed"), "true")
        self.assertIn("cook-mode", self.page.get_attribute("body", "class") or "")
        button.click()
        self.assertEqual(button.get_attribute("aria-pressed"), "false")


if __name__ == "__main__":
    unittest.main()
