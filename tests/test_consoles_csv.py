"""consoles_csv.py на выгрузках-заготовках Search Console и Яндекс Вебмастера (tests/fixtures/consoles)."""
from __future__ import annotations

import glob
import importlib.util
import os
import tempfile
import unittest
import zipfile

from support import FIXTURES, SCRIPTS, lines_with, run

C = os.path.join(FIXTURES, "consoles")


def csv_report(*args: str):
    return run("consoles_csv.py", *args)


def module():
    spec = importlib.util.spec_from_file_location("consoles_csv", os.path.join(SCRIPTS, "consoles_csv.py"))
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


class SearchConsole(unittest.TestCase):
    def test_zip_export(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = os.path.join(tmp, "example.com-Performance-on-Search-2026-12-05.zip")
            with zipfile.ZipFile(path, "w") as z:
                for f in glob.glob(os.path.join(C, "gsc_en", "*.csv")):
                    z.write(f, os.path.basename(f))
            r = csv_report(path)
        self.assertEqual(r.returncode, 0, r.stdout)
        out = r.stdout
        self.assertIn("фильтры выгрузки: Search type: Web; Date: Last 3 months", out)
        self.assertIn("пропустил (не про запросы и страницы): Countries.csv, Dates.csv, Devices.csv", out)
        self.assertIn("═══ Search Console · запросы (Queries.csv) · строк: 8", out)
        self.assertIn("═══ Search Console · страницы (Pages.csv) · строк: 4", out)
        self.assertLess(out.index("· запросы"), out.index("· страницы"), "сначала запросы, потом страницы")
        top = out[out.index("топ по кликам"):]
        self.assertLess(top.index("betitle"), top.index("subtitles for reels"), "топ — по кликам")
        self.assertTrue(lines_with(out, "[CT3] почти в топе", ": 3"))
        self.assertTrue(lines_with(out, "показы 850, клики 0", "позиция 8,4 — auto subtitles app"))
        self.assertTrue(lines_with(out, "позиция 12,7 — reels captions generator"), "CTR 0,5% < 2% — мало кликов")
        self.assertFalse(lines_with(out, "показы", "subtitles on page three"), "позиция 27 — не «почти в топе»")
        self.assertFalse(lines_with(out, "показы", "rare long query"), "6 показов — шум")
        self.assertTrue(lines_with(out, "позиция 11,2 — https://example.com/translate"))
        self.assertIn("сравнивать не с чем", out)

    def test_compare_mode_russian_interface(self):
        r = csv_report(os.path.join(C, "gsc_ru_compare", "Queries.csv"))
        self.assertEqual(r.returncode, 0, r.stdout)
        out = r.stdout
        self.assertIn("сравнение: «Последние 28 дней» против «Предыдущие 28 дней»", out)
        self.assertTrue(lines_with(out, "что просело: 2"))
        self.assertTrue(lines_with(out, "субтитры для рилс — клики 95 → 40, позиция 4,1 → 6,8"))
        self.assertTrue(lines_with(out, "перевод субтитров — клики 12 → 0"))
        self.assertFalse(lines_with(out, "betitle —"), "клики выросли — не просело")
        self.assertTrue(lines_with(out, "показы 300, клики 0", "позиция 14,5 — перевод субтитров"))


class Yandex(unittest.TestCase):
    def test_cp1251_semicolon(self):
        r = csv_report(os.path.join(C, "yandex_queries_cp1251.csv"))
        self.assertEqual(r.returncode, 0, r.stdout)
        self.assertIn("═══ Яндекс Вебмастер · запросы", r.stdout)
        self.assertTrue(lines_with(r.stdout, "показы 620, клики 0", "позиция 9,1 — сделать субтитры к видео"))
        self.assertTrue(lines_with(r.stdout, "150", "62,5%", "betitle"))

    def test_daily_columns_and_prev(self):
        r = csv_report(os.path.join(C, "yandex_daily.csv"), "--prev", os.path.join(C, "yandex_queries_cp1251.csv"))
        self.assertEqual(r.returncode, 0, r.stdout)
        self.assertIn("период: 2026-11-23 — 2026-11-30", r.stdout)
        self.assertTrue(lines_with(r.stdout, "35", "1 400", "5,4", "субтитры для рилс"),
                        "дни складываются, позиция — средняя по показам")
        self.assertTrue(lines_with(r.stdout, "субтитры на английском — показы 380 → 0 (пропал из выдачи)"))


class Errors(unittest.TestCase):
    def test_unknown_columns(self):
        r = csv_report(os.path.join(C, "unknown.csv"))
        self.assertEqual(r.returncode, 2)
        self.assertIn("не узнал колонки — «Name», «Amount», «Comment»", r.stdout)

    def test_missing_file_and_excel(self):
        self.assertEqual(csv_report("нет-такого.csv").returncode, 2)
        with tempfile.TemporaryDirectory() as tmp:
            xlsx = os.path.join(tmp, "report.xlsx")
            open(xlsx, "wb").close()
            r = csv_report(xlsx)
        self.assertEqual(r.returncode, 2)
        self.assertIn("файл Excel", r.stdout)


class Parsing(unittest.TestCase):
    def test_numbers(self):
        m = module()
        self.assertEqual(m.num("4,5%"), 4.5)
        self.assertEqual(m.num("1 234", integer=True), 1234)
        self.assertEqual(m.num("1,234", integer=True), 1234)
        self.assertEqual(m.num("1.234,5"), 1234.5)
        self.assertEqual(m.num("0.77 %"), 0.77)
        self.assertIsNone(m.num("-"))

    def test_encodings_and_delimiters(self):
        m = module()
        text = "Запрос;Показы\nа;1\n"
        for data in (text.encode("cp1251"), b"\xef\xbb\xbf" + text.encode("utf-8"), text.encode("utf-16")):
            self.assertEqual(m.split_rows(m.decode(data)), [["Запрос", "Показы"], ["а", "1"]])
        self.assertEqual(m.split_rows("sep=;\nQuery;Clicks\nx;1\n")[0], ["Query", "Clicks"])
        self.assertEqual(m.split_rows('Top queries,Clicks,CTR\n"a, b",1,"4,5%"\n')[1], ["a, b", "1", "4,5%"])

    def test_period_columns(self):
        m = module()
        self.assertEqual(m.metric_of("Last 28 days Clicks"), ("clicks", "Last 28 days"))
        self.assertEqual(m.metric_of("Предыдущие 28 дней Позиция"), ("position", "Предыдущие 28 дней"))
        self.assertEqual(m.metric_of("Средняя позиция клика"), ("-", ""))
        self.assertEqual(m.metric_of("2026-11-30_shows"), ("shows", "2026-11-30"))
        self.assertEqual(m._newer_first(["Previous 3 months", "Last 3 months"])[0], ["Last 3 months",
                                                                                    "Previous 3 months"])


if __name__ == "__main__":
    unittest.main()
