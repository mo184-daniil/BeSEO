#!/usr/bin/env python3
"""BeSEO: разбор выгрузки Google Search Console и Яндекс Вебмастера — запросы и страницы, которые почти в топе,
что просело и что даёт клики. Считает скрипт, а не ИИ в уме.

Примеры (PowerShell и bash одинаково):
    python scripts/consoles_csv.py example.com-Performance-on-Search-2026-12-05.zip   # ZIP из Search Console
    python scripts/consoles_csv.py Queries.csv                                        # один CSV из этого ZIP
    python scripts/consoles_csv.py yandex-queries.csv                                 # «Поисковые запросы» Вебмастера
    python scripts/consoles_csv.py december.csv --prev november.csv                   # что просело с прошлой выгрузки

Что принимает:
- Search Console → «Эффективность» → «Экспорт» → «Скачать CSV»: ZIP, внутри Queries.csv, Pages.csv, Countries.csv и
  другие (или один CSV из него). Режим «Сравнить» (у каждой метрики два периода) — тоже: тогда скрипт покажет, что
  просело. Английский и русский интерфейс: Top queries / Популярные запросы, Clicks / Клики, Impressions / Показы,
  CTR, Position / Позиция.
- Яндекс Вебмастер → «Поисковые запросы» → «Статистика запросов» → «Скачать таблицу» → CSV: колонки Запрос / Query,
  Показы, Клики, CTR, Средняя позиция; таблица по дням (колонки вида 2026-11-30_shows) — тоже, дни складываются.
- Разделитель (, ; табуляция) и кодировку (UTF-8 с BOM и без, UTF-16, cp1251 — так сохраняет Excel в русской Windows)
  определяет сам. Файл Excel (.xlsx, .xls) не читает — сохрани как CSV.
Колонки не узнал — пишет, какие нашёл, и выходит с кодом 2.

Что печатает по запросам и по страницам:
- топ по кликам;
- почти в топе (пункт CT3): позиция 4–20, показы есть, а кликов нет или CTR ниже порога — сначала самые
  показываемые; это кандидаты переписать title, description и первый абзац под запрос;
- что просело между двумя периодами (режим «Сравнить» в Search Console или --prev с прошлой выгрузкой).
Позиция за несколько дней или регионов — средняя, взвешенная по показам. CTR скрипт считает сам: клики / показы.

Только читает файлы, в сеть не ходит. Нужен Python 3.10+, без сторонних библиотек.
Код выхода: 0 — разобрал; 2 — файла нет, это не выгрузка консоли или колонки не узнал.
"""
from __future__ import annotations

import argparse
import csv
import io
import os
import re
import sys
import zipfile

for _stream in (sys.stdout, sys.stderr):  # консоль Windows по умолчанию не печатает кириллицу и ═
    if hasattr(_stream, "reconfigure"):
        _stream.reconfigure(encoding="utf-8", errors="replace", line_buffering=True)

csv.field_size_limit(10_000_000)

# Названия колонок, как их пишут Search Console и Вебмастер (англ. и рус. интерфейс), в нижнем регистре
DIMS = {
    "query": {"top queries", "популярные запросы", "query", "queries", "запрос", "запросы", "поисковый запрос",
              "поисковые запросы", "search query"},
    "page": {"top pages", "популярные страницы", "page", "pages", "url", "страница", "страницы", "адрес страницы",
             "landing page"},
}
METRICS = {
    "clicks": {"clicks", "клики", "кликов", "click"},
    "shows": {"impressions", "показы", "показов", "shows", "impression"},
    "ctr": {"ctr", "ctr, %", "ctr %", "ctr (%)"},
    "position": {"position", "позиция", "средняя позиция", "ср. позиция", "ср позиция", "average position",
                 "avg position", "avg. position", "средняя позиция показа", "average show position",
                 "avg show position"},
}
IGNORED = {"средняя позиция клика", "ср. позиция клика", "average click position", "avg click position", "спрос",
           "demand", "date", "дата", "host", "хост", "region", "регион", "device", "устройство", "country", "страна"}
OTHER_DIMS = {"country", "страна", "device", "устройство", "date", "дата", "search appearance",
              "вид в результатах поиска", "оформление в результатах поиска"}
OLD_WORDS = re.compile(r"previous|prior|before|предыдущ|прошл|ранее|до ", re.I)
DAILY = re.compile(r"^(\d{4}-\d{2}-\d{2}|\d{2}\.\d{2}\.\d{4})[_ ]+(shows|clicks|position|ctr|demand|показы|клики|"
                   r"позиция)$")
DAILY_METRIC = {"shows": "shows", "показы": "shows", "clicks": "clicks", "клики": "clicks", "position": "position",
                "позиция": "position", "ctr": "ctr"}
WHAT = {"query": ("запросы", "запрос"), "page": ("страницы", "страница")}


class NotConsole(Exception):
    """Это не выгрузка консоли или колонки незнакомые."""


def norm(text: str) -> str:
    return re.sub(r"\s+", " ", (text or "").replace("﻿", "").replace("ё", "е").replace("Ё", "Е")).strip().lower()


def decode(data: bytes) -> str:
    """UTF-8 (с BOM и без), UTF-16 с BOM (Excel «Юникод»), иначе cp1251 (Excel в русской Windows)."""
    if data.startswith((b"\xff\xfe", b"\xfe\xff")):
        return data.decode("utf-16")
    try:
        return data.decode("utf-8-sig")
    except UnicodeDecodeError:
        return data.decode("cp1251", errors="replace")


def split_rows(text: str) -> list[list[str]]:
    """Строки CSV; разделитель — тот из , ; табуляции, которого в заголовке больше всего (вне кавычек)."""
    lines = text.splitlines()
    if lines and re.fullmatch(r"(?i)sep=.", lines[0].strip()):  # подсказка Excel «sep=;»
        delim, lines = lines[0].strip()[-1], lines[1:]
    else:
        head = next((ln for ln in lines if ln.strip()), "")
        bare = re.sub(r'"[^"]*"', "", head)
        delim = max((",", ";", "\t"), key=bare.count)
    return [row for row in csv.reader(io.StringIO("\n".join(lines)), delimiter=delim) if any(c.strip() for c in row)]


def num(text: str, integer: bool = False) -> float | None:
    """«1 234», «1,234», «4,5%», «4.5 %», «0,77» → число. Пусто, «-», «~» → None."""
    s = (text or "").replace(" ", "").replace(" ", "").replace(" ", "").replace("%", "").strip()
    if s in ("", "-", "~", "—", "–"):
        return None
    if "," in s and "." in s:
        s = s.replace(".", "").replace(",", ".") if s.rfind(",") > s.rfind(".") else s.replace(",", "")
    elif "," in s:
        s = s.replace(",", "") if integer and re.fullmatch(r"\d{1,3}(,\d{3})+", s) else s.replace(",", ".")
    try:
        return float(s)
    except ValueError:
        return None


def metric_of(cell: str) -> tuple[str | None, str]:
    """Колонка → (метрика или None, период). «Clicks» → (clicks, ""); «Last 28 days Clicks» → (clicks, «Last 28 days»);
    «2026-11-30_shows» → (shows, «2026-11-30»). Средняя позиция клика, спрос, дата → ("-", "") — не нужны."""
    n, orig = norm(cell), re.sub(r"\s+", " ", (cell or "").replace("﻿", "")).strip()
    if n in IGNORED:
        return "-", ""
    for key, names in METRICS.items():
        if n in names:
            return key, ""
    m = DAILY.match(n)
    if m:
        return ("-" if m.group(2) == "demand" else DAILY_METRIC[m.group(2)]), m.group(1)
    for names, key in [(IGNORED, "-")] + [(v, k) for k, v in METRICS.items()]:
        for name in sorted(names, key=len, reverse=True):
            if n.endswith(" " + name):
                return key, orig[:len(orig) - len(name)].strip(" ()-:,")
            if n.startswith(name + " "):
                return key, orig[len(name):].strip(" ()-:,")
    return None, ""


class Table:
    """Строки по запросу или странице: {ключ: {период: [клики, показы, позиция×показы, показы с позицией, ctr]}}."""

    def __init__(self, kind: str, source: str, name: str):
        self.kind, self.source, self.name = kind, source, name
        self.periods: list[str] = []
        self.rows: dict[str, dict[str, list[float]]] = {}
        self.note = ""

    def add(self, key: str, period: str, metric: str, value: float | None, shows_hint: float | None) -> None:
        if value is None:
            return
        cell = self.rows.setdefault(key, {}).setdefault(period, [0.0, 0.0, 0.0, 0.0, -1.0])
        if metric == "clicks":
            cell[0] += value
        elif metric == "shows":
            cell[1] += value
        elif metric == "position" and value > 0:  # 0 — «нет данных» (Search Console пишет ноль вместо «-»)
            weight = shows_hint if shows_hint and shows_hint > 0 else 1.0
            cell[2] += value * weight
            cell[3] += weight
        elif metric == "ctr":
            cell[4] = value

    def stat(self, key: str, period: str) -> tuple[float, float, float | None, float | None]:
        """(клики, показы, CTR в %, позиция)."""
        c = self.rows.get(key, {}).get(period)
        if not c:
            return 0.0, 0.0, None, None
        ctr = c[0] / c[1] * 100 if c[1] > 0 else (c[4] if c[4] >= 0 else None)
        return c[0], c[1], ctr, (c[2] / c[3] if c[3] else None)


def parse_table(rows: list[list[str]], name: str) -> Table | dict | None:
    """Таблица запросов или страниц → Table; таблица фильтров Search Console → dict; страны, устройства, даты → None.
    Незнакомые колонки → NotConsole."""
    if not rows:
        raise NotConsole(f"{name}: файл пустой")
    head = rows[0]
    names = [norm(h) for h in head]
    if len(names) >= 2 and names[0] in ("filter", "фильтр") and names[1] in ("value", "значение"):
        return {r[0].strip(): r[1].strip() for r in rows[1:] if len(r) >= 2}
    cols = {kind: next((i for i, h in enumerate(names) if h in syn), None) for kind, syn in DIMS.items()}
    metrics = [(i, *metric_of(h)) for i, h in enumerate(head)]
    found = [(i, m, p) for i, m, p in metrics if m not in (None, "-")]
    if cols["query"] is None and cols["page"] is None:
        if names and names[0] in OTHER_DIMS and found:
            return None  # страны, устройства, даты — не про запросы
        raise NotConsole(f"{name}: не узнал колонки — " + ", ".join(f"«{h.strip()}»" for h in head)
                         + ". Нужны колонка запроса или страницы (Top queries / Популярные запросы / Запрос / Query, "
                           "Top pages / Популярные страницы / URL) и Клики или Показы (Clicks, Impressions)")
    if not any(m in ("clicks", "shows") for _, m, _ in found):
        raise NotConsole(f"{name}: нет колонок Клики / Показы (Clicks / Impressions) — нашёл: "
                         + ", ".join(f"«{h.strip()}»" for h in head))
    gsc = bool(set(names) & {"top queries", "популярные запросы", "top pages", "популярные страницы"})
    daily = any(DAILY.match(h) for h in names)
    source = "Search Console" if gsc else ("Яндекс Вебмастер" if daily or {"запрос", "показы"} <= set(names)
                                           else "выгрузка")
    labels = list(dict.fromkeys(p for _, _, p in found))
    if daily:  # по дням: складываем все дни в один период
        days = sorted(labels, key=_date_key)
        period_of = {p: f"{days[0]} — {days[-1]}" if len(days) > 1 else days[0] for p in labels}
    else:
        period_of = {p: p for p in labels}
    order = list(dict.fromkeys(period_of[p] for p in labels))
    note = ""
    if len(order) > 2:
        raise NotConsole(f"{name}: периодов больше двух ({', '.join(order)}) — выгрузи один период или сравнение двух")
    if len(order) == 2:
        order, note = _newer_first(order)

    tables = []
    for kind in ("query", "page"):
        key_col = cols[kind]
        if key_col is None:
            continue
        t = Table(kind, source, name)
        t.periods, t.note = order, note
        shows_col = {p: i for i, m, p in found if m == "shows"}
        for r in rows[1:]:
            if key_col >= len(r) or not r[key_col].strip():
                continue
            key = r[key_col].strip()
            for i, m, p in found:
                if i >= len(r):
                    continue
                si = shows_col.get(p)
                shows = num(r[si], integer=True) if si is not None and si < len(r) else None
                t.add(key, period_of[p], m, num(r[i], integer=m in ("clicks", "shows")), shows)
        tables.append(t)
    return tables[0] if len(tables) == 1 else tables


def _date_key(label: str) -> tuple:
    m = re.search(r"(\d{4})-(\d{2})-(\d{2})", label)
    if m:
        return int(m.group(1)), int(m.group(2)), int(m.group(3))
    m = re.search(r"(\d{1,2})[./](\d{1,2})[./](\d{2,4})", label)
    if m:
        y = int(m.group(3))
        return (y + 2000 if y < 100 else y), int(m.group(2)), int(m.group(1))
    return (0, 0, 0)


def _newer_first(two: list[str]) -> tuple[list[str], str]:
    """Два периода → [новый, старый]. По словам «Previous / Предыдущие», по датам в названии; иначе первый — новый
    (Search Console ставит текущий период первым)."""
    a, b = two
    if OLD_WORDS.search(a) and not OLD_WORDS.search(b):
        return [b, a], ""
    if OLD_WORDS.search(b) and not OLD_WORDS.search(a):
        return [a, b], ""
    ends = [max([_date_key(x) for x in re.findall(r"\d{4}-\d{2}-\d{2}|\d{1,2}[./]\d{1,2}[./]\d{2,4}", p)] or [(0,)])
            for p in two]
    if ends[0] != ends[1] and (0,) not in ends:
        return (two if ends[0] > ends[1] else [b, a]), ""
    return two, f"какой период новее, по названию не понял — считаю новым первый: «{a}»"


def read_input(path: str) -> list[tuple[str, list[list[str]]]]:
    """Файл → [(имя, строки CSV)]. ZIP — все CSV внутри. Excel → понятная ошибка."""
    if not os.path.isfile(path):
        raise NotConsole(f"файла нет: {path}")
    low = path.lower()
    if low.endswith((".xlsx", ".xls", ".ods")):
        raise NotConsole(f"{os.path.basename(path)} — файл Excel. Выгрузи CSV (в консоли — «Скачать CSV»; "
                         "в Excel — «Сохранить как» → «CSV UTF-8»)")
    if zipfile.is_zipfile(path):
        with zipfile.ZipFile(path) as z:
            names = z.namelist()
            if "[Content_Types].xml" in names:
                raise NotConsole(f"{os.path.basename(path)} — файл Excel. Выгрузи CSV или сохрани как «CSV UTF-8»")
            csvs = sorted((n for n in names if n.lower().endswith(".csv") and not n.endswith("/")),
                          key=lambda n: (0 if "quer" in n.lower() or "запрос" in n.lower() else
                                         1 if "page" in n.lower() or "страниц" in n.lower() else 2, n))
            if not csvs:
                raise NotConsole(f"{os.path.basename(path)}: в архиве нет CSV — нашёл: {', '.join(names[:10])}")
            return [(os.path.basename(n), split_rows(decode(z.read(n)))) for n in csvs]
    with open(path, "rb") as fh:
        return [(os.path.basename(path), split_rows(decode(fh.read())))]


def load(path: str) -> tuple[list[Table], dict, list[str]]:
    """(таблицы запросов и страниц, фильтры Search Console, пропущенные файлы)."""
    tables, filters, skipped, errors = [], {}, [], []
    files = read_input(path)
    for name, rows in files:
        try:
            res = parse_table(rows, name)
        except NotConsole as e:
            if len(files) == 1:
                raise
            errors.append(str(e))
            continue
        if res is None:
            skipped.append(name)
        elif isinstance(res, dict):
            filters.update(res)
        else:
            tables += res if isinstance(res, list) else [res]
    if not tables:
        raise NotConsole("; ".join(errors) or f"{os.path.basename(path)}: нет таблицы запросов или страниц "
                                               f"(пропустил: {', '.join(skipped)})")
    return tables, filters, skipped


# ─── вывод ───────────────────────────────────────────────────────────────────

def f1(x: float | None) -> str:
    return "—" if x is None else f"{x:.1f}".replace(".", ",")


def fint(x: float) -> str:
    return f"{int(round(x)):,}".replace(",", " ")


def cut(text: str, n: int = 70) -> str:
    return text if len(text) <= n else text[:n - 1] + "…"


def report(t: Table, top: int, min_shows: int, low_ctr: float, prev: Table | None = None) -> None:
    many, one = WHAT[t.kind]
    new = t.periods[0] if t.periods else ""
    old = t.periods[1] if len(t.periods) > 1 else None
    if prev is not None:  # --prev: прошлая выгрузка — второй период
        old_name = prev.periods[0] if prev.periods else ""
        for key, per in prev.rows.items():
            if old_name in per:
                t.rows.setdefault(key, {})["\x00prev"] = per[old_name]
        old = "\x00prev"
    keys = list(t.rows)
    span = f", период: {new}" if new else ""
    print(f"\n═══ {t.source} · {many} ({t.name}) · строк: {len(keys)}{span}")
    if old and old != "\x00prev":
        print(f"  сравнение: «{new}» против «{old}»")
    elif old:
        print(f"  сравнение с прошлой выгрузкой: {prev.name}")
    if t.note:
        print(f"  · {t.note}")

    # топ по кликам
    by_clicks = sorted(keys, key=lambda k: (-t.stat(k, new)[0], -t.stat(k, new)[1], k))
    by_clicks = [k for k in by_clicks if t.stat(k, new)[0] > 0][:top]
    print(f"\n  топ по кликам ({len(by_clicks)}):")
    if by_clicks:
        print(f"    {'клики':>7} {'показы':>8} {'CTR':>7} {'позиция':>8}  {one}")
    for k in by_clicks:
        c, s, ctr, pos = t.stat(k, new)
        print(f"    {fint(c):>7} {fint(s):>8} {f1(ctr) + '%':>7} {f1(pos):>8}  {cut(k)}")
    if not by_clicks:
        print("    кликов нет ни у одного — смотри блок ниже: где показы есть, а кликов нет")

    # CT3: почти в топе
    near = []
    for k in keys:
        c, s, ctr, pos = t.stat(k, new)
        if pos is not None and 4 <= pos <= 20 and s >= min_shows and (c == 0 or (ctr is not None and ctr < low_ctr)):
            near.append(k)
    near.sort(key=lambda k: (-t.stat(k, new)[1], k))
    print(f"\n  [CT3] почти в топе — позиция 4–20, показов от {min_shows}, кликов нет или CTR ниже "
          f"{f1(low_ctr)}%: {len(near)}")
    for k in near[:top * 2]:
        c, s, ctr, pos = t.stat(k, new)
        print(f"    показы {fint(s)}, клики {fint(c)}, CTR {f1(ctr)}%, позиция {f1(pos)} — {cut(k)}")
    if len(near) > top * 2:
        print(f"    … и ещё {len(near) - top * 2}")
    if near:
        print("    что делать: title и description со словами запроса, ответ на него в первом абзаце, ссылка с "
              "соседних страниц; нет подходящей страницы — кандидат на новую (CT1, CT2)")

    # что просело
    if not old:
        print("\n  что просело: сравнивать не с чем — выгрузи в режиме «Сравнить» (Search Console) "
              "или дай прошлую выгрузку: --prev <файл>")
        return
    fell = []
    for k in keys:
        c1, s1, _, p1 = t.stat(k, new)
        c0, s0, _, p0 = t.stat(k, old)
        why = []
        if c0 - c1 >= 3 and c1 <= c0 * 0.7:
            why.append(f"клики {fint(c0)} → {fint(c1)}")
        if s0 >= min_shows and s0 - s1 >= min_shows and s1 <= s0 * 0.7:
            why.append(f"показы {fint(s0)} → {fint(s1)}" if s1 else f"показы {fint(s0)} → 0 (пропал из выдачи)")
        if p0 is not None and p1 is not None and p1 - p0 >= 2 and s0 >= min_shows and s1 >= min_shows:
            why.append(f"позиция {f1(p0)} → {f1(p1)}")
        if why:
            fell.append((c0 - c1, s0 - s1, k, why))
    fell.sort(key=lambda x: (-x[0], -x[1], x[2]))
    print(f"\n  что просело: {len(fell)}")
    for _, _, k, why in fell[:top * 2]:
        print(f"    {cut(k)} — {', '.join(why)}")
    if len(fell) > top * 2:
        print(f"    … и ещё {len(fell) - top * 2}")
    if fell:
        print("    что делать: открой страницу — не сменились ли title, текст, адрес; проверь check_site.py "
              "(noindex, canonical, ответ 200); у запроса мог смениться спрос (сезон)")


def main() -> int:
    ap = argparse.ArgumentParser(
        prog="consoles_csv.py",
        description="BeSEO: разбор выгрузки Search Console («Эффективность» → «Экспорт», ZIP или CSV) и Яндекс "
                    "Вебмастера («Поисковые запросы», CSV): топ по кликам, почти в топе (CT3), что просело.",
        epilog="Код выхода: 0 — разобрал, 2 — файла нет, это не выгрузка консоли или колонки не узнал. "
               "Как выгрузить — knowledge/seo/consoles.md, раздел 5.",
    )
    ap.add_argument("file", nargs="?", help="ZIP или CSV из Search Console, CSV из Яндекс Вебмастера")
    ap.add_argument("--prev", metavar="ФАЙЛ", help="прошлая выгрузка того же отчёта — покажет, что просело")
    ap.add_argument("--top", type=int, default=10, metavar="N", help="сколько строк в топе (по умолчанию 10)")
    ap.add_argument("--min-shows", type=int, default=20, metavar="N",
                    help="меньше показов — не в счёт: шум (по умолчанию 20)")
    ap.add_argument("--low-ctr", type=float, default=2.0, metavar="ПРОЦ",
                    help="CTR ниже этого на позициях 4–20 — «мало кликов» (по умолчанию 2)")
    args = ap.parse_args()
    if not args.file:
        ap.print_help()
        return 2
    try:
        tables, filters, skipped = load(args.file)
        prev_tables = load(args.prev)[0] if args.prev else []
    except NotConsole as e:
        print(f"✗ {e}")
        return 2
    except (OSError, zipfile.BadZipFile, csv.Error) as e:
        print(f"✗ не прочитал файл: {e}")
        return 2
    if filters:
        print("фильтры выгрузки: " + "; ".join(f"{k}: {v}" for k, v in filters.items()))
    if skipped:
        print("пропустил (не про запросы и страницы): " + ", ".join(skipped))
    for t in tables:
        prev = next((p for p in prev_tables if p.kind == t.kind), None)
        if args.prev and prev is None:
            print(f"\n· в {os.path.basename(args.prev)} нет таблицы «{WHAT[t.kind][0]}» — сравнивать не с чем")
        report(t, max(1, args.top), max(0, args.min_shows), args.low_ctr, prev)
    print("\nЦифры — из выгрузки (видел). Позиции — средние за период; одна неделя — не тренд.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
