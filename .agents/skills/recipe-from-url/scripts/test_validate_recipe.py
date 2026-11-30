import tempfile
import unittest
from pathlib import Path

import contextlib
import io

from validate_recipe import main, validate

ROOT = Path(__file__).resolve().parents[4]
EXAMPLES = sorted((ROOT / "themes/cook/exampleSite/content/recipes").glob("[!_]*.md"))

GOOD = """+++
title = "테스트"
date = 2026-11-01
draft = true
servings = 2
prep_minutes = 5
cook_minutes = 10
ingredients = [{ name = "밥", amount = "1공기" }]
steps = ["볶는다."]
source_url = "https://example.com/x"
source_platform = "web"
+++
"""


def check(body):
    with tempfile.TemporaryDirectory() as tmp:
        p = Path(tmp) / "r.md"
        p.write_text(body, encoding="utf-8")
        return validate(p)


class ValidateRecipeTest(unittest.TestCase):
    def test_examples_exist(self):
        self.assertGreaterEqual(len(EXAMPLES), 2)

    def test_theme_examples_pass(self):
        for md in EXAMPLES:
            self.assertEqual(validate(md), [], md.name)

    def test_good_recipe_passes(self):
        self.assertEqual(check(GOOD), [])

    def test_empty_amount_is_allowed(self):
        self.assertEqual(check(GOOD.replace('amount = "1공기"', 'amount = ""')), [])

    def test_missing_frontmatter(self):
        self.assertTrue(check("# 제목만 있음\n"))

    def test_missing_ingredients_rejected(self):
        body = GOOD.replace('ingredients = [{ name = "밥", amount = "1공기" }]\n', "")
        self.assertTrue(any(e.startswith("ingredients") for e in check(body)))

    def test_empty_steps_rejected(self):
        body = GOOD.replace('steps = ["볶는다."]', "steps = []")
        self.assertTrue(any(e.startswith("steps") for e in check(body)))

    def test_missing_source_url_rejected(self):
        body = GOOD.replace('source_url = "https://example.com/x"\n', "")
        self.assertTrue(any(e.startswith("source_url") for e in check(body)))

    def test_non_http_source_url_rejected(self):
        body = GOOD.replace("https://example.com/x", "ftp://example.com/x")
        self.assertTrue(any(e.startswith("source_url") for e in check(body)))

    def test_zero_servings_rejected(self):
        self.assertTrue(any(e.startswith("servings") for e in check(GOOD.replace("servings = 2", "servings = 0"))))

    def test_bool_is_not_an_int(self):
        self.assertTrue(any(e.startswith("servings") for e in check(GOOD.replace("servings = 2", "servings = true"))))

    def test_unknown_platform_rejected(self):
        body = GOOD.replace('source_platform = "web"', 'source_platform = "myspace"')
        self.assertTrue(any(e.startswith("source_platform") for e in check(body)))

    def test_estimated_must_be_bool(self):
        body = GOOD.replace('amount = "1공기" }', 'amount = "1공기", estimated = "yes" }')
        self.assertTrue(any("estimated" in e for e in check(body)))

    def test_cli_skips_section_index(self):
        with tempfile.TemporaryDirectory() as tmp:
            idx = Path(tmp) / "_index.md"
            idx.write_text('+++\ntitle = "레시피"\n+++\n', encoding="utf-8")
            out = io.StringIO()
            with contextlib.redirect_stdout(out):
                code = main(["validate_recipe.py", str(idx)])
        self.assertEqual(code, 0)
        self.assertIn("SKIP", out.getvalue())

    def test_future_date_rejected(self):
        errors = check(GOOD.replace("date = 2026-11-01", "date = 2999-01-01T00:00:00+09:00"))
        self.assertTrue(any(e.startswith("date:") for e in errors), errors)


if __name__ == "__main__":
    unittest.main()
