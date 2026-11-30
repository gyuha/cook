import unittest

from fetch_source import classify_url, vtt_to_text


class ClassifyUrlTest(unittest.TestCase):
    def test_youtube_variants(self):
        for url in ("https://www.youtube.com/watch?v=abc123",
                    "https://youtu.be/abc123",
                    "https://www.youtube.com/shorts/abc123",
                    "https://m.youtube.com/watch?v=abc123"):
            self.assertEqual(classify_url(url), "youtube", url)

    def test_instagram(self):
        self.assertEqual(classify_url("https://www.instagram.com/reel/Cxyz/"), "instagram")
        self.assertEqual(classify_url("https://instagram.com/p/Cxyz/"), "instagram")

    def test_tiktok(self):
        self.assertEqual(classify_url("https://www.tiktok.com/@u/video/123"), "tiktok")
        self.assertEqual(classify_url("https://vm.tiktok.com/ZMabc/"), "tiktok")

    def test_x_and_twitter(self):
        self.assertEqual(classify_url("https://x.com/u/status/1"), "x")
        self.assertEqual(classify_url("https://twitter.com/u/status/1"), "x")

    def test_threads(self):
        self.assertEqual(classify_url("https://www.threads.net/@u/post/abc"), "threads")
        self.assertEqual(classify_url("https://www.threads.com/@u/post/abc"), "threads")

    def test_generic_web(self):
        self.assertEqual(classify_url("https://blog.example.com/recipe"), "web")

    def test_lookalike_host_is_not_youtube(self):
        self.assertEqual(classify_url("https://notyoutube.com/watch?v=1"), "web")
        self.assertEqual(classify_url("https://youtube.com.evil.example/watch"), "web")

    def test_invalid_input_raises(self):
        for bad in ("", "not a url", "ftp://example.com/x", "youtube.com/watch?v=1"):
            with self.assertRaises(ValueError, msg=bad):
                classify_url(bad)


class VttToTextTest(unittest.TestCase):
    VTT = """WEBVTT
Kind: captions
Language: ko

00:00:01.000 --> 00:00:03.000 align:start position:0%
김치를 <c>잘게</c> 썰어요

00:00:03.000 --> 00:00:05.000
김치를 <00:00:04.000><c>잘게</c> 썰어요

00:00:05.000 --> 00:00:07.000
밥을 넣고 볶아요
"""

    def test_strips_timestamps_tags_and_headers(self):
        text = vtt_to_text(self.VTT)
        self.assertNotIn("-->", text)
        self.assertNotIn("<", text)
        self.assertNotIn("WEBVTT", text)

    def test_collapses_consecutive_duplicates(self):
        self.assertEqual(vtt_to_text(self.VTT).splitlines(), ["김치를 잘게 썰어요", "밥을 넣고 볶아요"])


if __name__ == "__main__":
    unittest.main()
