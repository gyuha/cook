import unittest

from verify_platforms import check_row, parse_matrix

TABLE = """
| platform | url | method | status | checked | limit |
|---|---|---|---|---|---|
| tiktok | https://t/1 | yt-dlp | ok | 2026-11-30 | 캡션만 |
| instagram | https://i/1 | - | blocked | 2026-11-30 | 로그인 필요 |
"""


class VerifyPlatformsTest(unittest.TestCase):
    def test_parse_skips_header_and_rule(self):
        rows = parse_matrix(TABLE)
        self.assertEqual([r["platform"] for r in rows], ["tiktok", "instagram"])

    def test_ok_row_matches(self):
        row = parse_matrix(TABLE)[0]
        self.assertEqual(check_row(row, 0, {"method": "yt-dlp", "description": "x" * 40}), [])

    def test_ok_row_fails_on_short_text_or_wrong_method(self):
        row = parse_matrix(TABLE)[0]
        self.assertTrue(check_row(row, 0, {"method": "yt-dlp", "description": "short"}))
        self.assertTrue(check_row(row, 0, {"method": "og-meta", "description": "x" * 40}))
        self.assertTrue(check_row(row, 2, {"error": "yt-dlp-failed"}))

    def test_blocked_row_fails_when_actually_fetchable(self):
        row = parse_matrix(TABLE)[1]
        self.assertEqual(check_row(row, 2, {"error": "yt-dlp-failed"}), [])
        self.assertTrue(check_row(row, 0, {"method": "og-meta", "description": "x" * 40}))


if __name__ == "__main__":
    unittest.main()
