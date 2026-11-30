import unittest

from fetch_source import og_description, oembed_text


class FallbackParsingTest(unittest.TestCase):
    def test_og_description_unescapes_entities(self):
        page = '<head><meta property="og:description" content="&#xb808;&#xc2dc;&#xd53c; 물 550ml" /></head>'
        self.assertEqual(og_description(page), "레시피 물 550ml")

    def test_falls_back_to_name_description(self):
        self.assertEqual(og_description('<meta name="description" content="caption text">'), "caption text")

    def test_og_description_missing(self):
        self.assertIsNone(og_description("<html></html>"))

    def test_oembed_text_strips_markup_and_author(self):
        data = {"html": '<blockquote class="twitter-tweet"><p lang="en">Fried rice: 2 cups rice, '
                        '1 egg <a href="https://t.co/x">pic.twitter.com/x</a></p>&mdash; Cook (@cook) '
                        '<a href="https://x.com/cook/status/1">Jan 1</a></blockquote>'}
        self.assertEqual(oembed_text(data), "Fried rice: 2 cups rice, 1 egg pic.twitter.com/x")

    def test_oembed_text_empty(self):
        self.assertEqual(oembed_text({}), "")


if __name__ == "__main__":
    unittest.main()
