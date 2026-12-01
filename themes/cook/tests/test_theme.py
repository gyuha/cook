"""cook 테마 렌더링 테스트 — exampleSite 를 실제로 빌드해 HTML 결과를 단정한다."""
import json
import re
import subprocess
import tempfile
import tomllib
import unittest
from html.parser import HTMLParser
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
EXAMPLE = ROOT / "themes/cook/exampleSite/content"
BASE = "https://gyuha.github.io/cook/"
PREFIX = "/cook/"
VOID = {"meta", "link", "input", "img", "br", "hr", "source"}


class Page(HTMLParser):
    def __init__(self):
        super().__init__()
        self.stack = []
        self.lang = None
        self.metas = []
        self.hrefs = []
        self.srcs = []
        self.imgs = []
        self.in_feature = 0
        self.feature_hrefs = []
        self.stylesheets = []
        self.icons = []
        self.ingredients = 0
        self.steps = 0
        self.classes_seen = set()
        self.text = []
        self.headings = []

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        cls = (a.get("class") or "").split()
        self.classes_seen.update(cls)
        if tag == "html":
            self.lang = a.get("lang")
        if tag == "meta":
            self.metas.append(a)
        if tag in ("a", "link") and a.get("href") is not None:
            self.hrefs.append(a["href"])
        if re.fullmatch(r"h[1-6]", tag):
            self.headings.append(int(tag[1]))
        if tag == "img":
            self.imgs.append((cls, a.get("src")))
        if "feature" in cls:
            self.in_feature = len(self.stack) + 1
        if self.in_feature and tag == "a" and a.get("href"):
            self.feature_hrefs.append(a["href"])
        if tag in ("img", "script") and a.get("src") is not None:
            self.srcs.append(a["src"])
        if tag == "link" and a.get("rel") == "stylesheet":
            self.stylesheets.append(a["href"])
        if tag == "link" and a.get("rel") in ("icon", "apple-touch-icon"):
            self.icons.append((a.get("rel"), a.get("type"), a.get("href")))
        if tag == "li" and "ingredient" in cls:
            self.ingredients += 1
        if tag == "li" and any(t == "ol" and "steps" in c for t, c in self.stack):
            self.steps += 1
        if tag not in VOID:
            self.stack.append((tag, cls))

    def handle_endtag(self, tag):
        if self.in_feature and len(self.stack) <= self.in_feature:
            self.in_feature = 0
        while self.stack:
            t, _ = self.stack.pop()
            if t == tag:
                break

    def handle_data(self, data):
        self.text.append(data)


def parse(path):
    p = Page()
    p.feed(Path(path).read_text(encoding="utf-8"))
    return p


def frontmatter(path):
    raw = Path(path).read_text(encoding="utf-8")
    return tomllib.loads(raw.split("+++")[1])


def build(content_dir, dest):
    return subprocess.run(
        ["hugo", "--source", str(ROOT), "--contentDir", str(content_dir),
         "--baseURL", BASE, "--destination", str(dest), "--gc", "--minify"],
        capture_output=True, text=True,
    )


class ThemeTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls._tmp = tempfile.TemporaryDirectory()
        cls.out = Path(cls._tmp.name) / "site"
        cls.proc = build(EXAMPLE, cls.out)
        cls.recipes = sorted((EXAMPLE / "recipes").glob("*.md"))
        cls.recipes = [r for r in cls.recipes if r.name != "_index.md"]

    @classmethod
    def tearDownClass(cls):
        cls._tmp.cleanup()

    def recipe_page(self, md):
        return self.out / "recipes" / md.stem / "index.html"

    def test_build_succeeds_without_warnings(self):
        self.assertEqual(self.proc.returncode, 0, self.proc.stderr + self.proc.stdout)
        combined = self.proc.stderr + self.proc.stdout
        self.assertNotRegex(combined, r"\b(WARN|ERROR)\b")

    def test_ingredient_count_matches_frontmatter(self):
        self.assertTrue(self.recipes)
        for md in self.recipes:
            page = parse(self.recipe_page(md))
            self.assertEqual(page.ingredients, len(frontmatter(md)["ingredients"]), md.name)

    def test_step_count_matches_frontmatter(self):
        for md in self.recipes:
            page = parse(self.recipe_page(md))
            self.assertEqual(page.steps, len(frontmatter(md)["steps"]), md.name)

    def test_title_time_and_servings_rendered(self):
        for md in self.recipes:
            fm = frontmatter(md)
            page = parse(self.recipe_page(md))
            text = "".join(page.text)
            total = fm["prep_minutes"] + fm["cook_minutes"]
            self.assertIn(fm["title"], text)
            self.assertIn(f"{total}분", text)
            self.assertIn(f"{fm['servings']}인분", text)

    def test_estimated_marker_rendered_only_when_flagged(self):
        for md in self.recipes:
            fm = frontmatter(md)
            flagged = sum(1 for i in fm["ingredients"] if i.get("estimated"))
            text = "".join(parse(self.recipe_page(md)).text)
            self.assertEqual(text.count("(추정)"), flagged, md.name)

    def test_home_and_section_list_link_each_recipe(self):
        for listing in (self.out / "index.html", self.out / "recipes/index.html"):
            page = parse(listing)
            for md in self.recipes:
                self.assertIn(f"{PREFIX}recipes/{md.stem}/", page.hrefs, f"{listing.name}:{md.name}")

    def test_tag_pages_exist(self):
        self.assertTrue((self.out / "tags/index.html").exists())
        term_pages = [p for p in (self.out / "tags").glob("*/index.html")]
        tags = {t for md in self.recipes for t in frontmatter(md).get("tags", [])}
        self.assertGreaterEqual(len(term_pages), len(tags))

    def test_root_absolute_urls_use_subpath(self):
        pages = list(self.out.rglob("*.html"))
        self.assertTrue(pages)
        for html in pages:
            page = parse(html)
            for url in page.hrefs + page.srcs:
                if url.startswith("/") and not url.startswith("//"):
                    self.assertTrue(url.startswith(PREFIX), f"{html.relative_to(self.out)}: {url}")

    def test_linked_stylesheet_exists_in_output(self):
        page = parse(self.out / "index.html")
        self.assertTrue(page.stylesheets, "no stylesheet linked")
        for href in page.stylesheets:
            self.assertTrue(href.startswith(PREFIX), href)
            self.assertTrue((self.out / href[len(PREFIX):]).is_file(), href)

    def test_favicons_linked_and_exist_in_output(self):
        page = parse(self.out / "index.html")
        by_href = {href: (rel, typ) for rel, typ, href in page.icons}
        expected = {
            f"{PREFIX}favicon.ico": ("icon", None),
            f"{PREFIX}favicon.svg": ("icon", "image/svg+xml"),
            f"{PREFIX}apple-touch-icon.png": ("apple-touch-icon", None),
        }
        for href, expected_meta in expected.items():
            self.assertEqual(by_href.get(href), expected_meta, href)
            self.assertTrue((self.out / href[len(PREFIX):]).is_file(), href)

    def test_viewport_and_lang(self):
        for html in (self.out / "index.html", self.recipe_page(self.recipes[0])):
            page = parse(html)
            self.assertTrue(re.match(r"ko", page.lang or ""), page.lang)
            self.assertTrue(any(m.get("name") == "viewport" for m in page.metas))

    def test_example_has_recipe_with_image(self):
        self.assertTrue(any(frontmatter(md).get("image") for md in self.recipes))

    def test_thumbnail_rendered_on_card_and_hero_when_image_set(self):
        home = parse(self.out / "index.html")
        listing = parse(self.out / "recipes/index.html")
        for md in self.recipes:
            image = frontmatter(md).get("image")
            if not image:
                continue
            hero = parse(self.recipe_page(md))
            self.assertIn((["hero-image"], image), hero.imgs, md.name)
            self.assertIn((["thumb"], image), listing.imgs, md.name)

    def test_placeholder_rendered_for_card_without_image(self):
        listing = parse(self.out / "recipes/index.html")
        no_image = [md for md in self.recipes if not frontmatter(md).get("image")]
        self.assertTrue(no_image)
        self.assertIn("thumb-placeholder", listing.classes_seen)
        thumbs = [src for cls, src in listing.imgs if "thumb" in cls]
        self.assertEqual(len(thumbs), len(self.recipes) - len(no_image))

    def test_home_feature_holds_latest_recipe(self):
        latest = max(self.recipes, key=lambda md: frontmatter(md)["date"])
        home = parse(self.out / "index.html")
        self.assertIn("feature", home.classes_seen)
        self.assertEqual(home.feature_hrefs, [f"{PREFIX}recipes/{latest.stem}/"])
        self.assertIn("recipe-grid", home.classes_seen)

    def test_json_index_lists_every_recipe(self):
        data = json.loads((self.out / "index.json").read_text(encoding="utf-8"))
        by_url = {item["url"]: item for item in data}
        self.assertEqual(len(data), len(self.recipes))
        for md in self.recipes:
            fm = frontmatter(md)
            item = by_url[f"{PREFIX}recipes/{md.stem}/"]
            self.assertEqual(item["title"], fm["title"])
            self.assertEqual(item["tags"], fm.get("tags", []))
            self.assertEqual(item["ingredients"], [i["name"] for i in fm["ingredients"]])

    def test_heading_levels_never_skip(self):
        for html in self.out.rglob("*.html"):
            levels = parse(html).headings
            for prev, cur in zip(levels, levels[1:]):
                self.assertLessEqual(cur - prev, 1, f"{html.relative_to(self.out)}: {levels}")

    def test_home_empty_state_without_recipes(self):
        with tempfile.TemporaryDirectory() as tmp:
            empty = Path(tmp) / "content"
            empty.mkdir()
            dest = Path(tmp) / "site"
            proc = build(empty, dest)
            self.assertEqual(proc.returncode, 0, proc.stderr + proc.stdout)
            text = "".join(parse(dest / "index.html").text)
            self.assertIn("아직 레시피가 없어요", text)


if __name__ == "__main__":
    unittest.main()
