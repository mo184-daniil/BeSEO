"""check_site.py на сайтах-заготовках: локальный http.server, в интернет не ходит."""
from __future__ import annotations

import json
import os
import tempfile
import time
import unittest

from support import FIXTURES, SiteServer, lines_with, run


def check(*args: str, cwd: str | None = None):
    return run("check_site.py", *args, cwd=cwd)


class Basic(unittest.TestCase):
    def test_clean_site(self):
        with SiteServer("basic") as s:
            r = check(s.base)
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        out = r.stdout
        for item in ("D1", "D2", "D3", "C4", "B1", "B5", "E1", "E2", "E3", "E4", "AC1", "G1", "C6"):
            self.assertTrue(lines_with(out, "✓", f"[{item}]"), f"нет ✓ [{item}]\n{out}")
        self.assertTrue(lines_with(out, "✓ [D7]", "4 адресов"))
        self.assertTrue(lines_with(out, "✓ [D8]", "все 4 адресов"))
        self.assertTrue(lines_with(out, "· [C1]", "на боевом"), "локальный адрес: http→https пропускается")
        self.assertIn("итог: ✓ 15   ! 0   ✗ 0   ? 0", out)
        self.assertNotIn("═══ сеть", out)

    def test_short_hides_ok_lines(self):
        with SiteServer("basic") as s:
            r = check(s.base, "--short")
        self.assertEqual(r.returncode, 0)
        self.assertFalse(lines_with(r.stdout, "✓ ["))
        self.assertIn("итог: ✓ 15", r.stdout)

    def test_noindex_and_broken_sitemap_url(self):
        with SiteServer("noindex_broken") as s:
            r = check(s.base)
        self.assertEqual(r.returncode, 1)
        self.assertTrue(lines_with(r.stdout, "✗ [B5]", "/hidden: noindex"))
        self.assertTrue(lines_with(r.stdout, "✗ [D8]", "/missing → 404"))
        self.assertTrue(r.stdout.rstrip().endswith("код выхода 1: нашлись ✗ — это находки, а не поломка скрипта"))

    def test_duplicate_title_inside_site(self):
        with SiteServer("dup_title") as s:
            r = check(s.base)
        self.assertEqual(r.returncode, 0)
        self.assertTrue(lines_with(r.stdout, "! [E1] замечаний — 2", "/a: такой же title ещё на 1 стр."))

    def test_same_title_on_language_versions_is_not_duplicate(self):
        with SiteServer("hreflang") as s:
            r = check(s.base)
        self.assertEqual(r.returncode, 0, r.stdout)
        self.assertFalse(lines_with(r.stdout, "! [E1]"), r.stdout)
        self.assertTrue(lines_with(r.stdout, "· [E1] у языковых версий одинаковый title", "/ru/", "/en/"))
        self.assertTrue(lines_with(r.stdout, "✓ [F1]", "взаимность — на боевом"))

    def test_relative_canonical_slash_points_to_home(self):
        with SiteServer("rel_canonical") as s:
            r = check(s.base)
        self.assertEqual(r.returncode, 1, r.stdout)
        self.assertTrue(lines_with(r.stdout, "/a: canonical → /", "относительный адрес", "робот поймёт как"), r.stdout)
        self.assertTrue(lines_with(r.stdout, "/b: canonical → /"), r.stdout)
        self.assertTrue(lines_with(r.stdout, "canonical не полный адрес (/)"), "главная с «/» — только «неполный адрес»")

    def test_own_min_words_threshold(self):
        with SiteServer("basic") as s:
            r = check(s.base, "--min-words", "5000")
        self.assertTrue(lines_with(r.stdout, "! [B1]", "порог проекта 5000, --min-words"), r.stdout)
        self.assertFalse(lines_with(r.stdout, "✗ [B1]"), "меньше 30 слов — ✗, остальное — только «!»")

    def test_host_header(self):
        with SiteServer("by_host") as s:
            plain = check(s.base)
            as_prod = check(s.base, "--host", "example.test")
        self.assertTrue(lines_with(plain.stdout, "! [D1]", "закрывает весь сайт", "--host"))
        self.assertTrue(lines_with(as_prod.stdout, "✓ [D1]"))
        self.assertTrue(lines_with(as_prod.stdout, "✓ [D8]", "все 2 адресов"))
        self.assertTrue(lines_with(as_prod.stdout, "✓ [E3]"), "canonical на боевой домен сверяется по пути")
        self.assertIn("представляюсь доменом example.test", as_prod.stdout)


class Network(unittest.TestCase):
    def test_slow_pages_are_question_marks_not_errors(self):
        with SiteServer("slow") as s:
            start = time.monotonic()
            r = check(s.base, "--timeout", "1")
            took = time.monotonic() - start
        self.assertEqual(r.returncode, 0, "нет ответа — это «?», а не ✗")
        d8 = lines_with(r.stdout, "? [D8] проверено 0 из 16")
        self.assertTrue(d8, r.stdout)
        self.assertIn("3 страницы подряд без ответа", d8[0])
        self.assertIn("═══ сеть: адресов без ответа", r.stdout)
        self.assertLess(took, 40, "после серии «нет ответа» остальные страницы не ждёт")
        retry = lines_with(r.stdout, "for u in '", "curl -s -o /dev/null", "%{http_code}")
        self.assertTrue(retry, "команда, чтобы перепроверить только эти адреса с другой машины")
        self.assertIn(s.base, retry[0])

    def test_workers_same_output_and_parallel(self):
        with SiteServer("paced") as s:
            one = check(s.base, "--workers", "1")
            seq_max = s.max_active
            s.reset()
            many = check(s.base, "--workers", "6")
            par_max = s.max_active
        self.assertEqual(one.returncode, 0, one.stdout)
        self.assertEqual(one.stdout, many.stdout, "порядок и текст строк не зависят от --workers")
        self.assertEqual(seq_max, 1, "--workers 1 — строго по одному запросу")
        self.assertGreater(par_max, 1, "по умолчанию запросы идут параллельно")
        self.assertLessEqual(par_max, 6)


class Local(unittest.TestCase):
    def test_static_project_by_code(self):
        r = check("--local", os.path.join(FIXTURES, "sites", "basic"))
        self.assertEqual(r.returncode, 0, r.stdout)
        self.assertTrue(lines_with(r.stdout, "✓ [D1] robots.txt"))
        self.assertTrue(lines_with(r.stdout, "✓ [D7] sitemap.xml: 4 адресов"))
        self.assertIn("страницы в коде (HTML-файлы): 4", r.stdout)

    def test_nested_static_pages_and_relative_canonical(self):
        """public/pricing/index.html тоже страница; canonical «/» на ней — «я копия главной» (✗), «/blog/» на /blog — «!»."""
        r = check("--local", os.path.join(FIXTURES, "sites", "nested"))
        self.assertIn("страницы в коде (HTML-файлы): 3", r.stdout)
        self.assertIn("public/pricing/index.html: canonical → / — относительный адрес, робот поймёт как /, а страница /pricing",
                      r.stdout)
        self.assertIn("public/blog/index.html: canonical не полный адрес (/blog/)", r.stdout)
        self.assertNotIn("public/blog/index.html: canonical → ", r.stdout)

    def test_words_in_static_html(self):
        """Готовые HTML-файлы: слова считаются и по коду (B1), свой порог проекта работает и здесь."""
        r = check("--local", os.path.join(FIXTURES, "sites", "basic"))
        self.assertTrue(lines_with(r.stdout, "✓ [B1] текст есть в HTML"), r.stdout)
        r = check("--local", os.path.join(FIXTURES, "sites", "basic"), "--min-words", "5000")
        self.assertTrue(lines_with(r.stdout, "! [B1]", "порог проекта 5000"), r.stdout)

    def test_server_side_robots_and_sitemap(self):
        r = check("--local", os.path.join(FIXTURES, "projects", "fastapi_app"))
        self.assertEqual(r.returncode, 0, r.stdout)
        self.assertTrue(lines_with(r.stdout, "? [D1] robots.txt отдаёт сервер (main.py:"))
        self.assertTrue(lines_with(r.stdout, "? [D7] карту отдаёт сервер (main.py:"))
        self.assertTrue(lines_with(r.stdout, "? [A1] страницы собирает сервер (FastAPI)"))


class Decisions(unittest.TestCase):
    def _run(self, text: str, *extra: str, default_place: bool = False):
        with tempfile.TemporaryDirectory() as tmp, SiteServer("dup_title") as s:
            path = os.path.join(tmp, ".beseo", "decisions.md")
            os.makedirs(os.path.dirname(path))
            with open(path, "w", encoding="utf-8") as fh:
                fh.write(text)
            args = [s.base, *extra] if default_place else [s.base, "--decisions", path, *extra]
            return check(*args, cwd=tmp)

    def test_owner_decision_for_all_pages(self):
        r = self._run("# Решения владельца\n\n- E1 * — одинаковые заголовки так задуманы, решение 19.11\n")
        self.assertFalse(lines_with(r.stdout, "! [E1]"), r.stdout)
        self.assertTrue(lines_with(r.stdout, "· [E1] решение владельца: одинаковые заголовки так задуманы, "
                                             "решение 19.11 (2 адр.)"))
        self.assertIn("! 0", lines_with(r.stdout, "итог:")[0])

    def test_owner_decision_for_one_page_and_default_file(self):
        r = self._run("- E1 /a — только /a, решение владельца\n- B5 * — к этому сайту не относится\n",
                      "--short", default_place=True)
        self.assertTrue(lines_with(r.stdout, "! [E1] замечаний — 1", "/b:"), r.stdout)
        self.assertTrue(lines_with(r.stdout, "· [E1] решение владельца: только /a, решение владельца (1 адр.)"),
                        "строка решения видна и с --short")

    def test_min_words_from_decisions_file_and_flag_wins(self):
        text = "# Решения владельца\n\n- порог слов: 5000 — тонкие страницы по правилам проекта (docs/SEO.md)\n"
        r = self._run(text)
        self.assertTrue(lines_with(r.stdout, "! [B1]", "порог проекта 5000, decisions.md"), r.stdout)
        r = self._run(text, "--min-words", "40")
        self.assertFalse(lines_with(r.stdout, "! [B1]"), "флаг важнее строки в файле")


class JsonCompare(unittest.TestCase):
    def test_json_then_compare(self):
        with tempfile.TemporaryDirectory() as tmp, SiteServer("basic") as s:
            first = os.path.join(tmp, ".beseo", "scan-1.json")
            r1 = check(s.base, "--json", first, cwd=tmp)
            self.assertEqual(r1.returncode, 0, r1.stdout)
            self.assertTrue(os.path.isfile(os.path.join(tmp, ".beseo", ".gitignore")), ".beseo/ не уходит в git")
            with open(first, encoding="utf-8") as fh:
                snap = json.load(fh)
            self.assertEqual(snap["domains"], [s.base])
            self.assertEqual(len(snap["sitemap"][s.base]), 4)
            self.assertEqual(snap["pages"][f"{s.base}/about"]["title"], "О сервисе субтитров — Заготовка")
            self.assertTrue(any(i["id"] == "C4" and i["sign"] == "✓" for i in snap["items"]))

            same = check(s.base, "--compare", first, cwd=tmp)
            self.assertIn("без изменений", same.stdout)

            s.switch("basic_v2")
            r2 = check(s.base, "--compare", first, "--json", os.path.join(tmp, "scan-2.json"), cwd=tmp)
        out = r2.stdout
        self.assertEqual(r2.returncode, 1)
        block = out[out.index("═══ что изменилось с"):]
        self.assertLess(out.index("═══ что изменилось с"), out.index("итог:"), "блок — перед итоговой строкой")
        self.assertIn("(scan-1.json)", block)
        self.assertTrue(lines_with(block, "новые ✗ и !"))
        self.assertTrue(lines_with(block, "✗ [B5]", "/about: noindex"))
        self.assertTrue(lines_with(block, "✗ [D8]", "/pricing → 404"))
        self.assertTrue(lines_with(block, "пропали 1", "/contacts"))
        self.assertTrue(lines_with(block, "появились 1", "/blog"))
        self.assertTrue(lines_with(block, "появился noindex: 1", "/about"))
        self.assertTrue(lines_with(block, "сменился title: 1", "«О сервисе субтитров — Заготовка» → «О нас — Заготовка»"))
        self.assertTrue(lines_with(block, "сменился canonical: 1", "/home"))
        self.assertTrue(lines_with(block, "перестали отвечать 200: 1", "/pricing → 404"))

    def test_plain_output_has_no_compare_block(self):
        with SiteServer("basic") as s:
            r = check(s.base)
        self.assertNotIn("что изменилось", r.stdout)

    def test_compare_with_missing_file(self):
        with SiteServer("basic") as s:
            r = check(s.base, "--compare", "нет-такого.json")
        self.assertEqual(r.returncode, 0)
        self.assertIn("не прочитал нет-такого.json", r.stdout)


class Usage(unittest.TestCase):
    def test_no_target_is_exit_2(self):
        r = check()
        self.assertEqual(r.returncode, 2)


if __name__ == "__main__":
    unittest.main()
