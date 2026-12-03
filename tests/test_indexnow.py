"""indexnow.py без --send на локальном сайте-заготовке: ничего не отправляет, в интернет не ходит."""
from __future__ import annotations

import unittest

from support import SiteServer, lines_with, run

KEY = "0123456789abcdef"  # лежит в tests/fixtures/sites/basic/0123456789abcdef.txt


class DryRun(unittest.TestCase):
    def test_key_file_and_sitemap(self):
        with SiteServer("basic") as s:
            r = run("indexnow.py", s.base, "--key", KEY)
        self.assertEqual(r.returncode, 0, r.stdout)
        self.assertIn("локальный адрес — только проверка", r.stdout)
        self.assertTrue(lines_with(r.stdout, ": 4 адресов"))
        self.assertTrue(lines_with(r.stdout, f"{s.base}/about"))
        self.assertIn("Ничего не отправлено", r.stdout)

    def test_missing_key_file(self):
        with SiteServer("basic") as s:
            r = run("indexnow.py", s.base, "--key", "ffffffffffffffff")
        self.assertEqual(r.returncode, 1)
        self.assertTrue(lines_with(r.stdout, "✗", "/ffffffffffffffff.txt отвечает 404"))

    def test_bad_key_format(self):
        r = run("indexnow.py", "example.com", "--key", "short")
        self.assertEqual(r.returncode, 2)
        self.assertIn("8–128 символов", r.stdout)


if __name__ == "__main__":
    unittest.main()
