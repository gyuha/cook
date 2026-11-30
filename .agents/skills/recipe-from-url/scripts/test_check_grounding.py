import unittest

from check_grounding import grounded, source_text, ungrounded

TEXT = "오늘은 김치 볶음밥을 만들어요. 신김치 한 컵, 대파 조금, 참기름 한 숟가락 넣고 볶아주세요."


class GroundedTest(unittest.TestCase):
    def test_exact_name_with_spaces_ignored(self):
        self.assertTrue(grounded("김치볶음밥", TEXT))

    def test_token_match(self):
        self.assertTrue(grounded("대파 (흰 부분)", TEXT))

    def test_missing_ingredient(self):
        self.assertFalse(grounded("버터", TEXT))

    def test_single_char_tokens_do_not_count(self):
        self.assertFalse(grounded("소 금", TEXT))

    def test_empty_source_is_never_grounded(self):
        self.assertFalse(grounded("김치", ""))

    def test_ungrounded_lists_only_missing(self):
        ings = [{"name": "신김치"}, {"name": "버터"}, {"name": "참기름"}]
        self.assertEqual(ungrounded(ings, TEXT), ["버터"])

    def test_source_text_joins_fields_and_skips_none(self):
        text = source_text({"title": "제목", "description": None, "transcript": "자막"})
        self.assertIn("제목", text)
        self.assertIn("자막", text)


if __name__ == "__main__":
    unittest.main()
