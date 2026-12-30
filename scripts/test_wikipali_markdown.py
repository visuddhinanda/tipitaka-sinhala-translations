import unittest

from scripts.wikipali_markdown import escape_paragraph_numbers, restore_paragraph_numbers


class ParagraphNumbers(unittest.TestCase):
    def test_multiple_lines(self):
        raw = "1. මා\n  28. **文字**\r\n   9.\t{{note|1. 注}}\n12."
        text, offsets = escape_paragraph_numbers(raw)
        self.assertEqual(text, "1\\. මා\n  28\\. **文字**\r\n   9\\.\t{{note|1. 注}}\n12\\.")
        self.assertEqual(len(offsets), 4)
        self.assertEqual(escape_paragraph_numbers(text), (text, []))
        self.assertEqual(restore_paragraph_numbers(text, offsets), raw)

    def test_non_markers(self):
        for raw in ("1.25", "段落 1. 内容", "1.正文", "1.. 内容", "    1. 代码",
                    r"1\. 原转义", "1234567890. 段号", "1.&#32;", "1) 内容"):
            with self.subTest(raw=raw):
                self.assertEqual(escape_paragraph_numbers(raw), (raw, []))

    def test_existing_escape(self):
        raw = "1\\. 甲\n2. 乙\n3.\r\n"
        text, offsets = escape_paragraph_numbers(raw)
        self.assertEqual(len(offsets), 2)
        self.assertEqual(restore_paragraph_numbers(text, offsets), raw)

    def test_mismatched_positions(self):
        with self.assertRaises(ValueError):
            restore_paragraph_numbers("1. 内容", [1])
