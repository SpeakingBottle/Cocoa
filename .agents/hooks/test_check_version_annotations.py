#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""check_version_annotations.py 的自测。"""

from __future__ import annotations

import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import check_version_annotations as checker


def hits(line: str, path: str = "a.py") -> int:
    return len(checker.scan_text(path, line, path))


class VersionAnnotationTests(unittest.TestCase):
    def test_chinese_version_colon(self):
        self.assertEqual(hits("# v1.2.3：修复登录"), 1)

    def test_chinese_parenthetical(self):
        self.assertEqual(hits("功能（v1.2.3）", path="a.md"), 1)

    def test_chinese_since(self):
        self.assertEqual(hits("自 v1.2.3 起支持批量导入", path="a.md"), 1)

    def test_chinese_current_version_note(self):
        self.assertEqual(hits("本版新增：批量导入", path="a.md"), 1)

    def test_feedback_id(self):
        self.assertEqual(hits("反馈编号：F-2026-001", path="a.md"), 1)

    def test_english_added_in(self):
        self.assertEqual(hits("Added in v1.2.3.", path="a.md"), 1)

    def test_english_since(self):
        self.assertEqual(hits("Since v1.2.3, the API returns 409.", path="a.md"), 1)

    def test_english_version_verb(self):
        self.assertEqual(hits("v1.2.3 fixed the retry loop.", path="a.md"), 1)

    def test_dependency_version_not_flagged(self):
        self.assertEqual(hits("RuoYi v3.9.2", path="a.md"), 0)
        self.assertEqual(hits("Added support for Python v3.12.0.", path="a.md"), 0)

    def test_rule_text_not_flagged(self):
        self.assertEqual(
            hits("不叠加「本版新增 / 修改」「反馈编号」等演进注释", path="a.md"), 0
        )

    def test_comment_after_string(self):
        self.assertEqual(hits("x = 1  # v1.2.3: real note"), 1)

    def test_hash_inside_string(self):
        self.assertEqual(hits('message = "# v1.2.3: not a comment"'), 0)

    def test_double_slash_inside_string(self):
        self.assertEqual(hits('url = "https://example.com/v1.2.3"'), 0)

    def test_comment_marker_in_code(self):
        self.assertEqual(hits("const x = 1; // v1.2.3: note", path="a.js"), 1)


class ExemptionTests(unittest.TestCase):
    def test_history_is_exempt(self):
        self.assertTrue(checker.is_exempt("doc/history-version/a.md"))

    def test_changelog_is_exempt(self):
        self.assertTrue(checker.is_exempt("CHANGELOG.md"))

    def test_live_doc_is_not_exempt(self):
        self.assertFalse(checker.is_exempt("doc/system-design/a.md"))

    def test_in_flight_version_docs_are_exempt(self):
        self.assertTrue(checker.is_exempt("doc/v1.2.3-implementation-guide.md"))
        self.assertTrue(checker.is_exempt("doc/v1.2.3-test-report.md"))
        self.assertFalse(checker.is_exempt("doc/v1.2.3-other.md"))


if __name__ == "__main__":
    unittest.main(verbosity=2)
