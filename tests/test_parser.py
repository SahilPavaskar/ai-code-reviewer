import unittest

from aicodereviewer.parser import parse_unified_diff


class ParserTests(unittest.TestCase):
    def test_parse_added_lines_with_line_numbers(self):
        diff = """diff --git a/app.py b/app.py
--- a/app.py
+++ b/app.py
@@ -1,2 +1,3 @@
 import os
+API_KEY = "abc123456789abcdef"
 print("hi")
+print("bye")
"""
        files = parse_unified_diff(diff)

        self.assertEqual(len(files), 1)
        self.assertEqual(files[0].path, "app.py")
        self.assertEqual([line.line_number for line in files[0].added_lines], [2, 4])


if __name__ == "__main__":
    unittest.main()
