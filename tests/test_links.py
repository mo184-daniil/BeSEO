"""Ссылки между .md комплекта не битые: файлы и «раздел N» на месте (логика — tests/check_links.py)."""
from __future__ import annotations

import os
import tempfile
import unittest

import check_links


class Links(unittest.TestCase):
    def test_kit_links(self):
        bad, secbad = check_links.check()
        self.assertEqual(bad, [], "битые ссылки на файлы")
        self.assertEqual(secbad, [], "ссылки на раздел, которого нет в файле")

    def test_checker_catches_breakage(self):
        with tempfile.TemporaryDirectory() as tmp:
            with open(os.path.join(tmp, "a.md"), "w", encoding="utf-8") as fh:
                fh.write("## 1. Начало\n\n## 2. Дальше\n")
            with open(os.path.join(tmp, "b.md"), "w", encoding="utf-8") as fh:
                fh.write("[a.md](a.md), раздел 2 · [a.md](a.md), разделы 1 и 3 · [нет](c.md) · "
                         "[сайт](https://example.com) · [якорь](#x)\n")
            bad, secbad = check_links.check(tmp)
        self.assertEqual(bad, [("b.md", "c.md")])
        self.assertEqual(secbad, [("b.md", "a.md", "3")])


if __name__ == "__main__":
    unittest.main()
