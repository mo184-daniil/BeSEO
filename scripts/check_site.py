#!/usr/bin/env python3
"""BeSEO: проверка SEO — что сайт отдаёт на самом деле, а до выкладки — что написано в коде.

Примеры (PowerShell и bash одинаково):
    python scripts/check_site.py example.com                       # один домен
    python scripts/check_site.py example.ru example.com            # несколько доменов (языковые версии)
    python scripts/check_site.py example.com --short               # только проблемы и итог
    python scripts/check_site.py example.com --indexnow-key KEY    # ещё проверить файл ключа IndexNow
    python scripts/check_site.py --tg-bot example_bot              # карточка бота на t.me
    python scripts/check_site.py --tg-channel example_channel      # публичная лента t.me/s/
    python scripts/check_site.py --miniapp-host app.example.com    # хост Mini App закрыт от индекса
    python scripts/check_site.py http://localhost:8000             # сайт запущен у тебя: правки до выкладки
    python scripts/check_site.py http://127.0.0.1:8000 --host example.com  # сайт выбирает версию по домену
    python scripts/check_site.py --local .                         # по коду, в сеть не ходит

Только GET и HEAD, ничего не меняет и не атакует. Запускай только на своих сайтах:
после каждой выкладки, где менялись страницы, заголовки или адреса.

Локальный адрес (http://localhost:8000, 127.0.0.1:5000, адрес с портом или *.test) — те же пункты по сайту,
запущенному у тебя. Страницы из карты проверяются на этом адресе (путь тот же), canonical сверяется по пути.
Пропускает то, что видно только на боевом домене: переход http→https, www, взаимность hreflang (C1, C2, F3).
Сайт отдаёт robots.txt, карту и язык по домену (тестовому адресу — «Disallow: /» и пустую карту) — добавь
--host <боевой домен>: скрипт представится им (заголовок Host), а ходить будет на локальный адрес.

С --local только читает файлы проекта и в сеть не ходит: robots.txt, карта сайта, title, description,
canonical, Open Graph и noindex по коду (Next.js App Router — точно, pages/ и HTML — примерно). Если robots.txt
и карту отдаёт сервер (FastAPI, Flask, Django, Express — маршрут в коде), пишет «?» и просит проверить на сайте.

Каждая строка начинается с ID пункта чек-листа (knowledge/checklist/INDEX.md):
  ✓ — в порядке, ! — посмотреть, ✗ — сломано, · — справка (не считается),
  ? — не проверено: адрес не ответил или проверить можно только на сайте (не считается проблемой).
Адреса, которые не ответили (таймаут, обрыв связи), собраны в конце одним блоком «сеть» — это не находка на сайте.
Код выхода: 0 — нет ✗; 1 — есть ✗ (это находки на сайте, а не поломка скрипта — так и пишет последней строкой);
2 — не указан ни домен, ни --local, ни флаг Telegram.

Сколько ждёт: каждый запрос — до 10 секунд (--timeout), не ответил — ещё одна попытка. Проверка страниц карты (D8)
идёт не дольше 5 минут (--max-time) и останавливается после 3 «нет ответа» подряд: что не успел — так и пишет.
Два домена с картой на 20–30 страниц — обычно 2–3 минуты. Агенту: запускай с таймаутом команды 10 минут или в фоне.
Ход работы печатает в stderr строками «· …» — видно, даже когда вывод идёт в файл. Кодировку UTF-8 и вывод без
задержки включает сам: PYTHONIOENCODING и python -u не нужны.

Нужен только Python 3.10+, без сторонних библиотек. Работает в Windows, macOS и Linux.
"""
from __future__ import annotations

import argparse
import os
import random
import re
import string
import sys
import time
import urllib.error
import urllib.request
import urllib.robotparser
from html import unescape
from urllib.parse import urlsplit

for _stream in (sys.stdout, sys.stderr):  # консоль Windows по умолчанию не печатает ✓ и ═; построчно — прогресс виден
    if hasattr(_stream, "reconfigure"):
        _stream.reconfigure(encoding="utf-8", errors="replace", line_buffering=True)

UA = "beseo-check/1.0"
AI_SEARCH_BOTS = ("OAI-SearchBot", "PerplexityBot", "Claude-SearchBot")
PREVIEW_HOSTS = re.compile(
    r"(^|\.)(localhost|127\.0\.0\.1|0\.0\.0\.0)$|\.(vercel\.app|netlify\.app|pages\.dev|workers\.dev|"
    r"onrender\.com|herokuapp\.com|ngrok-free\.app|ngrok\.io|trycloudflare\.com|loca\.lt)$",
    re.I,
)
LOCAL_HOST = re.compile(  # адрес у себя или в своей сети: http, порт, без www и https-перехода
    r"^(localhost|127(\.\d{1,3}){3}|0\.0\.0\.0|::1|10(\.\d{1,3}){3}|192\.168(\.\d{1,3}){2}|"
    r"172\.(1[6-9]|2\d|3[01])(\.\d{1,3}){2})$|\.(localhost|local|test|internal)$",
    re.I,
)
SHOW_MAX = 10  # сколько адресов показывать в одной строке

totals = {"✓": 0, "!": 0, "✗": 0, "?": 0}
NET: list[tuple[str, str, str]] = []  # (ID пунктов, адрес, ошибка) — адреса, которые не ответили
SHORT = False
TIMEOUT = 10.0  # секунд на один запрос (--timeout)
HOST_HEADER: str | None = None  # --host: каким доменом представиться локальному сайту (заголовок Host)
LOCAL_NETLOCS: set[str] = set()  # хост:порт локальных адресов — только им шлём чужой Host
MAX_TIME = 300.0  # секунд на проверку страниц карты одного домена (--max-time)
MAX_BODY = 5_000_000  # больше страницы не читаем


def progress(text: str) -> None:
    """Ход работы — в stderr, чтобы не мешать отчёту."""
    print(f"· {text}", file=sys.stderr)


class _NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, *a, **k):  # переходы не выполняем: нам важен сам код 301/302
        return None


_open = urllib.request.build_opener(_NoRedirect).open


def fetch(url: str, method: str = "GET", tries: int = 2) -> tuple[int, dict, str]:
    """Возвращает (код, заголовки, тело). Код 0 — нет ответа (сеть, TLS, таймаут); тогда тело — текст ошибки."""
    err = ""
    for attempt in range(tries):
        time.sleep(0.3 if attempt == 0 else 2.0 * attempt)  # бережно к своему же серверу
        headers = {"User-Agent": UA}
        if HOST_HEADER and urlsplit(url).netloc.lower() in LOCAL_NETLOCS:
            headers["Host"] = HOST_HEADER  # сайт выбирает язык или версию по домену — представляемся боевым
        req = urllib.request.Request(url, method=method, headers=headers)
        try:
            with _open(req, timeout=TIMEOUT) as r:
                body = r.read(MAX_BODY).decode("utf-8", "replace") if method != "HEAD" else ""
                return r.status, {k.lower(): v for k, v in r.headers.items()}, body
        except urllib.error.HTTPError as e:
            return e.code, {k.lower(): v for k, v in (e.headers or {}).items()}, ""
        except Exception as e:  # сеть, TLS, таймаут
            err = str(e)
    return 0, {}, err


def mark(sign: str, item: str, text: str) -> None:
    if sign in totals:
        totals[sign] += 1
    if SHORT and sign in ("✓", "·"):
        return
    print(f"  {sign} [{item}] {text}")


def net_fail(items: str, url: str, err: str) -> None:
    """Адрес не ответил (таймаут, обрыв, TLS): это не находка на сайте. Копим в блок «сеть», считаем как «?»."""
    totals["?"] += 1
    NET.append((items, url, re.sub(r"\s+", " ", err or "нет ответа").strip()[:70]))
    progress(f"нет ответа: {url}")


def no_dns(err: str) -> bool:
    return bool(re.search(r"getaddrinfo|Name or service not known|nodename nor servname|No address associated|"
                          r"Temporary failure in name resolution", err or "", re.I))


def target_of(arg: str) -> tuple[str, str, bool]:
    """Аргумент → (база адреса, хост, локальный ли). example.com → https://example.com;
    http://localhost:8000 или адрес с портом → как есть (локальный или тестовый сайт)."""
    a = arg.strip()
    m = re.match(r"^(https?)://", a, re.I)
    rest = a[m.end():] if m else a
    hostport = rest.split("/", 1)[0].strip()
    try:
        parts = urlsplit("//" + hostport)
        host, port = (parts.hostname or hostport).lower(), parts.port
    except ValueError:
        host, port = hostport.lower(), None
    if LOCAL_HOST.search(host) or port is not None:
        return f"{(m.group(1).lower() if m else 'http')}://{hostport}", host, True
    return f"https://{hostport}", hostport.lower(), False


def to_base(url: str, base: str) -> str:
    """Тот же путь, но на проверяемом адресе: https://example.com/a?b → http://localhost:8000/a?b."""
    try:
        p = urlsplit(url)
    except ValueError:
        return url
    return base + (p.path or "/") + (f"?{p.query}" if p.query else "")


def worst(signs: list[str]) -> str:
    return "✗" if "✗" in signs else ("!" if "!" in signs else "✓")


def short_list(items: list[str]) -> str:
    head = "; ".join(items[:SHOW_MAX])
    return head + (f"; … и ещё {len(items) - SHOW_MAX}" if len(items) > SHOW_MAX else "")


_ATTR = re.compile(r"""([\w:-]+)\s*=\s*(?:"([^"]*)"|'([^']*)'|([^\s>]+))""")


def attrs(tag: str) -> dict:
    out = {}
    for m in _ATTR.finditer(tag):
        val = next(g for g in (m.group(2), m.group(3), m.group(4)) if g is not None)
        out[m.group(1).lower()] = unescape(val)
    return out


def parse(html: str) -> dict:
    parts = re.split(r"</head\s*>", html, maxsplit=1, flags=re.I)
    head, body = parts[0], parts[-1]
    links = [attrs(t) for t in re.findall(r"<link\b[^>]*>", head, re.I)]
    metas = [attrs(t) for t in re.findall(r"<meta\b[^>]*>", head, re.I)]

    def meta(key: str, name: str):
        for a in metas:
            if a.get(key, "").lower() == name:
                return a.get("content", "")
        return None

    alt, canonical = {}, None
    for a in links:
        rel = a.get("rel", "").lower().split()
        if "alternate" in rel and "hreflang" in a and "href" in a:
            alt[a["hreflang"]] = a["href"]
        if "canonical" in rel and canonical is None:
            canonical = a.get("href")
    title = re.search(r"<title[^>]*>(.*?)</title\s*>", head, re.S | re.I)
    lang = re.search(r"""<html\b[^>]*?\blang\s*=\s*["']?([\w-]+)""", html, re.I)
    clean = re.sub(r"<(script|style|noscript|template)\b.*?</\1\s*>", " ", body, flags=re.S | re.I)
    return {
        "title": unescape(re.sub(r"\s+", " ", title.group(1))).strip() if title else None,
        "description": meta("name", "description"),
        "robots": meta("name", "robots") or "",
        "viewport": meta("name", "viewport"),
        "og_image": meta("property", "og:image"),
        "og_url": meta("property", "og:url"),
        "og_title": meta("property", "og:title"),
        "og_description": meta("property", "og:description"),
        "canonical": canonical,
        "lang": lang.group(1) if lang else None,
        "alt": alt,
        "h1": len(re.findall(r"<h1[\s>]", clean, re.I)),
        "words": len(re.sub(r"<[^>]+>", " ", clean).split()),
        # JSON-LD — только для справки: какие типы разметки есть (H1–H7 проверяет агент)
        "ld_types": sorted({t for block in re.findall(
            r"""<script\b[^>]*type\s*=\s*["']?application/ld\+json["']?[^>]*>(.*?)</script\s*>""", html, re.S | re.I)
            for t in re.findall(r'"@type"\s*:\s*"([\w:/.-]+)"', block)}),
        "has_ld": bool(re.search(r"""type\s*=\s*["']?application/ld\+json""", html, re.I)),
    }


def host_of(url: str) -> str:
    try:
        return (urlsplit(url).hostname or "").lower()
    except ValueError:
        return ""


def is_preview(url: str, own_hosts: set[str]) -> bool:
    h = host_of(url)
    return bool(h) and h not in own_hosts and bool(PREVIEW_HOSTS.search(h))


# ─── сайт ────────────────────────────────────────────────────────────────────

def site_checks(arg: str, indexnow_key: str | None, max_pages: int, own_hosts: set[str], pages: dict) -> int:
    """Пункты по одному домену или локальному адресу. Возвращает, сколько страниц карты взято в проверку."""
    base, d, local = target_of(arg)
    if local:
        LOCAL_NETLOCS.add(urlsplit(base).netloc.lower())
    as_host = f", представляюсь доменом {HOST_HEADER}" if local and HOST_HEADER else ""
    print(f"\n{base}" + (f" (локальный или тестовый адрес{as_host}: переходы http→https и www не проверяю)"
                          if local else ""))
    progress(f"{base}: главная, переадресации, robots.txt, карта сайта")
    home = f"{base}/"
    hosts = own_hosts | ({d} | ({HOST_HEADER.lower()} if HOST_HEADER else set()) if local else set())
    hint = "" if HOST_HEADER else " Сайт выбирает версию по домену — добавь --host <боевой домен>."

    # D1, D2, D3 — robots.txt
    code, _, robots = fetch(f"{base}/robots.txt")
    robots_text = robots if code == 200 else ""
    if code == 0:
        net_fail("D1 D2 D3", f"{base}/robots.txt", robots)
    else:
        if code >= 500:
            mark("✗", "D1", f"robots.txt → {code}: при ошибке сервера Google может перестать обходить сайт")
        elif code != 200:
            mark("!", "D1", f"robots.txt → {code}: файла нет (всё открыто). Шаблон — knowledge/templates/robots.txt")
        else:
            rp = urllib.robotparser.RobotFileParser()
            rp.parse(robots_text.splitlines())
            if not rp.can_fetch("beseo-any-bot", home) and local:
                mark("!", "D1", "на этом адресе robots.txt закрывает весь сайт — для тестового адреса это нормально, "
                                "если боевой открыт." + hint)
                code = 0  # D2 и D3 по закрытому тестовому robots ничего не скажут
            elif not rp.can_fetch("beseo-any-bot", home):
                mark("✗", "D1", "robots.txt закрывает весь сайт для всех (Disallow: /) — так можно только на тестовом сервере")
            else:
                mark("✓", "D1", "robots.txt 200, главная открыта для роботов")
    has_map = re.search(r"(?im)^\s*sitemap:\s*(\S+)", robots_text)
    if code != 0:
        mark("✓" if has_map else "!", "D2", f"строка Sitemap: в robots.txt {'есть' if has_map else 'НЕТ'}")
        rp_ai = urllib.robotparser.RobotFileParser()
        rp_ai.parse(robots_text.splitlines())
        closed = [b for b in AI_SEARCH_BOTS if robots_text and not rp_ai.can_fetch(b, home)]
        unnamed = [b for b in AI_SEARCH_BOTS
                   if not re.search(rf"(?im)^\s*user-agent:\s*{re.escape(b)}\s*$", robots_text)]
        if closed:
            mark("!", "D3", f"закрыты AI-поисковики: {', '.join(closed)} — их ответы не сошлются на сайт")
        elif unnamed:
            mark("·", "D3", f"не упомянуты явно: {', '.join(unnamed)} — пускаются по общему правилу, это нормально")
        else:
            mark("✓", "D3", "AI-поисковики упомянуты явно и пущены")

    # C1 — http → https, C2 — один хост: www или без (только на боевом домене)
    if local:
        mark("·", "C1", "переход http→https проверь на боевом домене")
        mark("·", "C2", "www и без www проверь на боевом домене")
    else:
        code, h, err = fetch(f"http://{d}/", tries=1)
        loc = h.get("location", "")
        if code == 0:
            net_fail("C1", f"http://{d}/", err)
        elif code in (301, 308) and loc.startswith("https://"):
            mark("✓", "C1", f"http → {code} {loc}")
        elif code in (302, 303, 307) and loc.startswith("https://"):
            mark("!", "C1", f"http → {code} (временный переход) — лучше постоянный 301")
        elif code == 200:
            mark("✗", "C1", "сайт открывается по http без перехода на https")
        else:
            mark("!", "C1", f"http://{d}/ → {code} {loc}".rstrip() + " — проверь вручную")

        bare = d[4:] if d.startswith("www.") else d
        code_w, hw, err_w = fetch(f"https://www.{bare}/", tries=1)
        code_b, hb, err_b = fetch(f"https://{bare}/", "HEAD", tries=1)
        if code_w in (301, 308) and bare in hw.get("location", "") and "www." not in hw.get("location", ""):
            mark("✓", "C2", f"www.{bare} → {code_w} {hw.get('location', '')}")
        elif code_b in (301, 308) and "www." in hb.get("location", ""):
            mark("✓", "C2", f"{bare} → {code_b} {hb.get('location', '')} (основной — www)")
        elif code_w == 0 and no_dns(err_w):
            mark("·", "C2", f"www.{bare} не отвечает (нет DNS-записи) — дублей хоста нет")
        elif code_w == 0 or code_b == 0:
            net_fail("C2", f"https://www.{bare}/" if code_w == 0 else f"https://{bare}/", err_w if code_w == 0 else err_b)
        else:
            mark("!", "C2", f"www.{bare} → {code_w}, {bare} → {code_b} — выбери один адрес и переадресуй второй (301)")

    # C4 — случайный адрес отдаёт 404
    junk = "beseo-check-" + "".join(random.choices(string.ascii_lowercase + string.digits, k=10))
    code, h, err = fetch(f"{base}/{junk}", tries=1)
    if code == 0:
        net_fail("C4", f"{base}/{junk}", err)
    elif code in (404, 410):
        mark("✓", "C4", f"несуществующий адрес → {code}")
    elif code == 200:
        mark("✗", "C4", "несуществующий адрес → 200 («мягкая» 404): поисковик видит тысячи пустых страниц")
    else:
        mark("!", "C4", f"несуществующий адрес → {code} {h.get('location', '')}".rstrip())

    # D7 — карта сайта
    sitemap_url = has_map.group(1) if has_map else f"{base}/sitemap.xml"
    if local:
        sitemap_url = to_base(sitemap_url, base)
    code, _, smap = fetch(sitemap_url)
    urls = re.findall(r"<loc>\s*([^<\s]+)\s*</loc>", smap) if code else []
    if "<sitemapindex" in smap:  # индекс карт: берём адреса из вложенных карт
        nested = []
        for sub in urls[:20]:
            sub = to_base(sub, base) if local else sub
            c, _, s = fetch(sub)
            if c == 0:
                net_fail("D7", sub, s)
            nested += re.findall(r"<loc>\s*([^<\s]+)\s*</loc>", s) if c else []
        urls = nested
    if code == 0:
        net_fail("D7 D8", sitemap_url, smap)
    elif local and code == 200 and not urls:
        mark("!", "D7", f"на этом адресе карта пустая ({sitemap_url}) — страницы карты не проверить." + hint)
    else:
        mark("✓" if code == 200 and urls else "✗", "D7", f"карта сайта {code}: {len(urls)} адресов ({sitemap_url})")
    bad_hosts = [u for u in urls if is_preview(u, hosts)]
    if bad_hosts:
        mark("✗", "C6", "в карте адреса localhost или превью: " + short_list(bad_hosts))
    if len(urls) > max_pages:
        mark("·", "D7", f"проверю первые {max_pages} из {len(urls)} (флаг --max-pages)")

    # D8 — каждая страница карты отвечает 200 без перехода
    broken = []
    todo = [to_base(u, base) for u in urls[:max_pages]] if local else urls[:max_pages]
    started, silent, done, quiet, stopped = time.monotonic(), 0, 0, 0, ""
    if todo:
        progress(f"{base}: страницы карты — {len(todo)} шт., до {int(MAX_TIME)} с")
    for u in todo:
        if time.monotonic() - started > MAX_TIME:
            stopped = f"за {int(MAX_TIME)} с не успел — запусти с --max-time 600 или --max-pages 50"
            break
        if silent >= 3:
            stopped = "3 страницы подряд без ответа — сайт не отвечает или режет частые запросы, остальные не проверял"
            break
        done += 1
        if done % 20 == 0:
            progress(f"{base}: страницы карты {done}/{len(todo)}")
        code, hdrs, html = fetch(u)
        if code == 0:
            silent += 1
            quiet += 1
            net_fail("D8", u, html)
            continue
        silent = 0
        if code != 200:
            broken.append(f"{u} → {code} {hdrs.get('location', '')}".rstrip())
            continue
        pages[u] = parse(html)
        pages[u]["x_robots"] = hdrs.get("x-robots-tag", "")
        pages[u]["local"] = local
    if broken:
        mark("✗", "D8", "в карте не 200: " + short_list(broken))
    if quiet or stopped:
        mark("?", "D8", f"проверено {done - quiet} из {len(todo)} страниц карты, без ответа {quiet}"
                        + (f"; {stopped}" if stopped else "")
                        + " — пункты по страницам (B1, E1, E2, AC1 и др.) неполные, перепроверь позже")
    elif urls and not broken:
        mark("✓", "D8", f"все {len(todo)} адресов карты отвечают 200 без перехода"
                        + (" (на этом адресе, пути из карты)" if local else ""))

    # L1 — ключ IndexNow
    if indexnow_key:
        code, _, key = fetch(f"{base}/{indexnow_key}.txt")
        if code == 0:
            net_fail("L1", f"{base}/{indexnow_key}.txt", key)
        elif code == 200 and key.strip() == indexnow_key:
            mark("✓", "L1", f"файл ключа IndexNow /{indexnow_key}.txt → 200, ключ совпадает")
        elif code == 200:
            mark("✗", "L1", f"файл ключа /{indexnow_key}.txt есть, но в нём не тот ключ")
        else:
            mark("✗", "L1", f"файл ключа IndexNow /{indexnow_key}.txt → {code} — файла нет, выложи его")

    # L3 — llms.txt (необязательный, не считается)
    code, _, llms = fetch(f"{base}/llms.txt", tries=1)
    if code == 0:
        net_fail("L3", f"{base}/llms.txt", llms)
    else:
        mark("·", "L3", f"/llms.txt → {code}" + (" — есть" if code == 200 and llms.strip()
                                                 else " — необязательно: Google и Яндекс его не используют"))
    return len(todo)


# ─── страницы из карты ───────────────────────────────────────────────────────

def page_checks(pages: dict, own_hosts: set[str], todo: int) -> None:
    if not pages:
        return
    print(f"\nстраницы из карты: разобрано {len(pages)} из {todo}"
          + (" (остальные — не 200, см. D8, или не ответили, см. блок «сеть»)" if len(pages) < todo else ""))
    quiet: set[str] = set()  # пункты, где часть адресов не ответила: «✓ все» по ним не пишем
    local_hreflang = False
    found: dict[str, list[tuple[str, str]]] = {k: [] for k in
                                               ("B1", "B5", "E1", "E2", "E3", "E4", "AC1", "G1", "C6", "F1", "F3")}

    titles: dict[str, list[str]] = {}
    descs: dict[str, list[str]] = {}
    for u, p in pages.items():
        if p.get("synthetic"):
            continue
        if p["title"]:
            titles.setdefault(p["title"], []).append(u)
        if p["description"]:
            descs.setdefault(p["description"], []).append(u)

    def ukey(url: str, page: dict) -> str:
        return _path_of(url) if page.get("local") else url.rstrip("/")

    def lang_links(page: dict) -> set[str]:  # языковые версии страницы по hreflang
        return {ukey(v, page) for v in page["alt"].values()}

    def same_text(index: dict, val: str, u: str, p: dict) -> tuple[int, int]:
        """Сколько других страниц с тем же текстом: (дубли на том же сайте, языковые версии)."""
        dups = langs = 0
        for v in index.get(val, []):
            if v == u:
                continue
            q = pages[v]
            if ukey(v, q) in lang_links(p) or ukey(u, p) in lang_links(q):
                langs += 1  # ru/en/uk-версии одной страницы — не дубль
            elif host_of(v) == host_of(u):
                dups += 1  # дубль считаем только внутри одного сайта
        return dups, langs

    lang_same_title: list[str] = []
    for u, p in list(pages.items()):
        if p.get("synthetic"):
            continue
        # B1 — текст в HTML без JavaScript
        if p["words"] < 30:
            found["B1"].append(("✗", f"{u}: {p['words']} слов (поисковик видит пустую страницу)"))
        elif p["words"] < 80:
            found["B1"].append(("!", f"{u}: {p['words']} слов"))
        # B5 — noindex
        if "noindex" in p["robots"].lower() or "noindex" in p["x_robots"].lower():
            found["B5"].append(("✗", f"{u}: noindex"))
        # E1 — title (длина — ориентир, не лимит)
        if not p["title"]:
            found["E1"].append(("✗", f"{u}: нет title"))
        else:
            if is_generic_title(p["title"]):
                found["E1"].append(("✗", f"{u}: title «{p['title']}» — шаблонный, не говорит, о чём страница"))
            else:
                dups, langs = same_text(titles, p["title"], u, p)
                if dups:
                    found["E1"].append(("!", f"{u}: такой же title ещё на {dups} стр. этого сайта"))
                if langs:
                    lang_same_title.append(u)
            if len(p["title"]) > 60:
                found["E1"].append(("!", f"{u}: {len(p['title'])} зн. (ориентир, не лимит)"))
        # E2 — description
        if not p["description"]:
            found["E2"].append(("✗", f"{u}: нет description"))
        else:
            dups, _ = same_text(descs, p["description"], u, p)
            if dups:
                found["E2"].append(("!", f"{u}: такое же description ещё на {dups} стр. этого сайта"))
            if len(p["description"]) > 160:
                found["E2"].append(("!", f"{u}: {len(p['description'])} зн. (ориентир, не лимит)"))
        # E3 — canonical на саму себя
        can = p["canonical"]
        if can is None:
            found["E3"].append(("!", f"{u}: нет canonical"))
        elif not can.startswith("http"):
            found["E3"].append(("!", f"{u}: canonical не полный адрес ({can})"))
        elif (_path_of(can) != _path_of(u)) if p.get("local") else (can.rstrip("/") != u.rstrip("/")):
            found["E3"].append(("✗", f"{u}: canonical → {can}"))
        # E4 — lang и viewport
        if not p["lang"]:
            found["E4"].append(("✗", f"{u}: нет <html lang>"))
        if p["viewport"] is None:
            found["E4"].append(("!", f"{u}: нет meta viewport"))
        # AC1 — один h1 (доступность, не SEO)
        if p["h1"] != 1:
            found["AC1"].append(("!", f"{u}: h1 — {p['h1']}"))
        # G1 — og:image полным адресом
        if not p["og_image"]:
            found["G1"].append(("!", f"{u}: нет og:image (некрасивое превью в мессенджерах)"))
        elif not p["og_image"].startswith("http"):
            found["G1"].append(("!", f"{u}: og:image не полный адрес ({p['og_image']})"))
        # C6 — localhost и превью в canonical и og:url
        hosts = own_hosts | ({host_of(u)} if p.get("local") else set())
        for label, val in (("canonical", can), ("og:url", p["og_url"])):
            if val and is_preview(val, hosts):
                found["C6"].append(("✗", f"{u}: {label} → {val}"))
        # F1, F3 — hreflang
        if p["alt"]:
            if not any(k.lower() == "x-default" for k in p["alt"]):
                found["F1"].append(("!", f"{u}: нет x-default"))
            own = {k: v for k, v in p["alt"].items() if k.lower() != "x-default"}
            if p.get("local"):  # на локальном адресе — только ссылка на себя по пути; взаимность — на боевом
                local_hreflang = True
                if _path_of(u) not in {_path_of(v) for v in own.values()}:
                    found["F1"].append(("✗", f"{u}: hreflang не ссылается на саму страницу"))
                continue
            if u not in own.values() and u.rstrip("/") not in {v.rstrip("/") for v in own.values()}:
                found["F1"].append(("✗", f"{u}: hreflang не ссылается на саму страницу"))
            for lang, other_url in own.items():
                if other_url.rstrip("/") == u.rstrip("/"):
                    continue
                other = pages.get(other_url)
                if other is None:
                    code, _, html = fetch(other_url)
                    if code == 0:
                        net_fail("F3", other_url, html)
                        quiet |= {"F1", "F3"}
                        continue
                    if code != 200:
                        found["F3"].append(("✗", f"{u}: hreflang {lang} → {other_url} отвечает {code}"))
                        continue
                    other = pages[other_url] = {**parse(html), "x_robots": "", "synthetic": True}
                if other["alt"] != p["alt"]:
                    found["F1"].append(("✗", f"{u}: hreflang не взаимный с {other_url}"))

    ok_text = {
        "B1": "текст есть в HTML без JavaScript", "B5": "noindex нет", "E1": "title есть и разные",
        "E2": "description есть и разные", "E3": "canonical на себя", "E4": "lang и viewport есть",
        "AC1": "один h1 на странице (доступность, не SEO)", "G1": "og:image полным адресом",
        "C6": "нет localhost и превью в canonical и og:url", "F1": "hreflang взаимный, с x-default",
        "F3": "адреса hreflang отвечают 200",
    }
    has_hreflang = any(p["alt"] for p in pages.values() if not p.get("synthetic"))
    if local_hreflang:
        ok_text["F1"] = "hreflang с x-default и ссылкой на себя (взаимность — на боевом)"
        quiet.add("F3")
    real = sum(1 for p in pages.values() if not p.get("synthetic"))
    report_found(found, ok_text, skip=() if has_hreflang else ("F1", "F3"), quiet=quiet,
                 scope=f"все {real} разобранных стр." if real < todo else "все страницы")
    if local_hreflang:
        mark("·", "F3", "локальный адрес: взаимность hreflang и ответы других языковых адресов проверь на боевом")
    real_pages = {u: p for u, p in pages.items() if not p.get("synthetic")}
    if real_pages:
        no_ld = [u for u, p in real_pages.items() if not p.get("has_ld")]
        types = sorted({t for p in real_pages.values() for t in p.get("ld_types", [])})
        mark("·", "H", f"JSON-LD (разметка для поисковика) есть на {len(real_pages) - len(no_ld)} из {len(real_pages)} стр."
             + (f", типы: {', '.join(types[:8])}" if types else "")
             + (f"; нет на: {short_list(no_ld)}" if no_ld else "")
             + " — какая разметка нужна какой странице, смотрит агент по H1–H7")
    if lang_same_title:
        mark("·", "E1", f"у языковых версий одинаковый title ({short_list(lang_same_title)}) — это не дубль; "
                        "title на языке страницы обычно лучше в поиске, если это не решение владельца")


def report_found(found: dict, ok_text: dict, skip: tuple = (), quiet: set = frozenset(),
                 scope: str = "все страницы") -> None:
    for item, rows in found.items():
        if item in skip:
            continue
        if not rows:
            if item not in quiet:  # часть адресов не ответила — «✓ все» было бы неправдой
                mark("✓", item, f"{ok_text[item]}: {scope}")
            continue
        note = " — доступность, не SEO" if item == "AC1" else ""
        mark(worst([s for s, _ in rows]), item, f"замечаний — {len(rows)}{note}: " + short_list([t for _, t in rows]))


# ─── по коду: сайт ещё не выложен (--local) ──────────────────────────────────

GENERIC_TITLES = {
    "home", "home page", "homepage", "главная", "главная страница", "untitled", "document", "create next app",
    "react app", "vite app", "vite + react", "vite + react + ts", "vite + vue", "my app", "app", "next.js",
    "new page", "index", "page", "title", "website", "my website", "сайт", "мой сайт", "astro", "sveltekit app",
}
PAGE_FILE = re.compile(r"^page\.(tsx|jsx|ts|js|mdx|md)$")
LAYOUT_FILE = re.compile(r"^layout\.(tsx|jsx|ts|js)$")
OG_FILE = re.compile(r"^(opengraph|twitter)-image\.(png|jpe?g|gif|tsx|jsx|ts|js)$")
LOCAL_SKIP = {"node_modules", ".git", ".next", ".beseo", ".berkn", ".besecurity", ".vercel", ".turbo",
              ".svelte-kit", ".nuxt", ".output", "coverage", ".cache", "dist", "build", "out"}
DYN = "задан кодом (переменная или generateMetadata) — проверь после выкладки"


CODE_EXT = (".py", ".js", ".mjs", ".cjs", ".ts", ".go", ".rb", ".php", ".java", ".kt", ".cs", ".rs", ".ex")
CODE_SKIP = LOCAL_SKIP | {"venv", ".venv", "env", "__pycache__", "site-packages", "vendor", "public", "static",
                          "assets", "migrations", "tests", "test", "__tests__", "docs"}
ROUTE = {
    "robots": re.compile(r"""['"`]\^?/?robots\\?\.txt"""),
    "sitemap": re.compile(r"""['"`]\^?/?sitemap[\w-]*\\?\.xml"""),
}
SERVER_PY = re.compile(r"(?im)^\s*(fastapi|flask|django|starlette|aiohttp|sanic|litestar|quart|tornado)\b")
SERVER_JS = re.compile(r'"(express|fastify|koa|hono|@nestjs/core|@hapi/hapi)"\s*:')
SERVER_NAMES = {"fastapi": "FastAPI", "flask": "Flask", "django": "Django", "express": "Express", "@nestjs/core": "NestJS",
                "@hapi/hapi": "hapi"}


def server_site(root: str) -> tuple[str | None, dict[str, str]]:
    """Сайт, где страницы, robots.txt и карту отдаёт сервер: (фреймворк или None, {"robots"|"sitemap": "файл:строка"})."""
    fw = None
    for sub in ("", "backend", "server", "api", "app", "src"):
        d = os.path.join(root, sub)
        for f in ("requirements.txt", "requirements.in", "pyproject.toml", "Pipfile", "setup.py"):
            m = SERVER_PY.search(_read(os.path.join(d, f)))
            fw = fw or (m and SERVER_NAMES.get(m.group(1).lower(), m.group(1).capitalize()))
        m = SERVER_JS.search(_read(os.path.join(d, "package.json")))
        fw = fw or (m and SERVER_NAMES.get(m.group(1), m.group(1).capitalize()))
    routes: dict[str, str] = {}
    seen = 0
    for dirpath, dirnames, filenames in os.walk(root):
        dirnames[:] = [x for x in dirnames if x not in CODE_SKIP and not x.startswith(".")]
        for f in filenames:
            if not f.endswith(CODE_EXT) or ".min." in f:
                continue
            path = os.path.join(dirpath, f)
            seen += 1
            if seen > 5000 or os.path.getsize(path) > 1_000_000:
                continue
            src = _read(path)
            for key, rx in ROUTE.items():
                if key not in routes:
                    m = rx.search(src)
                    if m:
                        routes[key] = f"{_rel(path, root)}:{src.count(chr(10), 0, m.start()) + 1}"
            if len(routes) == 2:
                return fw, routes
    return fw, routes


def is_generic_title(title: str | None) -> bool:
    return bool(title) and title.strip().lower() in GENERIC_TITLES


def _read(path: str) -> str:
    try:
        with open(path, encoding="utf-8", errors="replace") as fh:
            return fh.read()
    except OSError:
        return ""


def _rel(path: str, root: str) -> str:
    return os.path.relpath(path, root).replace("\\", "/")


def _match(src: str, i: int) -> int:
    """Индекс парной скобки к src[i]; строки и комментарии JS пропускает. -1 — не нашёл."""
    pairs = {"{": "}", "[": "]", "(": ")"}
    stack, j, n = [], i, len(src)
    while j < n:
        c = src[j]
        if c in "'\"`":
            j += 1
            while j < n and src[j] != c:
                j += 2 if src[j] == "\\" else 1
        elif src.startswith("//", j):
            k = src.find("\n", j)
            j = n if k < 0 else k
        elif src.startswith("/*", j):
            k = src.find("*/", j + 2)
            j = n if k < 0 else k + 1
        elif c in pairs:
            stack.append(pairs[c])
        elif c in ")]}":
            if not stack or stack.pop() != c:
                return -1
            if not stack:
                return j
        j += 1
    return -1


def _split_top(body: str) -> list[str]:
    """Делит тело объекта JS по запятым верхнего уровня."""
    out, depth, start, j, n = [], 0, 0, 0, len(body)
    while j < n:
        c = body[j]
        if c in "'\"`":
            j += 1
            while j < n and body[j] != c:
                j += 2 if body[j] == "\\" else 1
        elif body.startswith("//", j):
            k = body.find("\n", j)
            j = n if k < 0 else k
        elif c in "{[(":
            depth += 1
        elif c in "}])":
            depth -= 1
        elif c == "," and depth == 0:
            out.append(body[start:j])
            start = j + 1
        j += 1
    out.append(body[start:])
    return out


def js_obj(text: str) -> dict | None:
    """Литерал объекта JS (текст начинается с «{») → {ключ верхнего уровня: сырое значение}. Не объект — None."""
    text = (text or "").lstrip()
    if not text.startswith("{"):
        return None
    end = _match(text, 0)
    if end < 0:
        return None
    res = {}
    for seg in _split_top(text[1:end]):
        seg = re.sub(r"^\s*(?:(?://[^\n]*|/\*.*?\*/)\s*)+", "", seg, flags=re.S)
        m = re.match(r"\s*['\"]?([\w$-]+)['\"]?\s*:\s*(.*)$", seg, re.S)
        if m:
            res[m.group(1)] = m.group(2).strip()
    return res


def js_str(v: str | None) -> str | None:
    """Строковый литерал JS → текст. Выражение, переменная, шаблон с ${…} → None."""
    if not v:
        return None
    v = re.sub(r"\s+as\s+const\s*$", "", v.strip())
    m = re.fullmatch(r"""(['"`])((?:\\.|(?!\1).)*)\1\s*(?://[^\n]*)?""", v, re.S)
    if not m or "${" in m.group(2):
        return None
    return m.group(2)


def next_metadata(src: str) -> tuple[dict | None, str]:
    """metadata или generateMetadata из page/layout Next.js → (ключи, 'static' | 'dynamic' | '')."""
    m = re.search(r"export\s+const\s+metadata\b[^=]*=\s*\{", src)
    if m:
        return (js_obj(src[m.end() - 1:]) or {}), "static"
    m = re.search(r"export\s+(?:async\s+)?function\s+generateMetadata\s*\(", src)
    if m:
        close = _match(src, m.end() - 1)
        brace = src.find("{", close + 1) if close > 0 else -1
        end = _match(src, brace) if brace > 0 else -1
        body = src[brace:end + 1] if end > 0 else ""
        r = re.search(r"return\s*\{", body)
        return ((js_obj(body[r.end() - 1:]) or {}) if r else {}), "dynamic"
    return None, ""


def _title_of(meta: dict) -> dict | None:
    v = meta.get("title")
    if v is None:
        return None
    s = js_str(v)
    if s is not None:
        return {"value": s}
    o = js_obj(v)
    if o is not None:
        return {k: js_str(o.get(k)) for k in ("default", "template", "absolute")}
    return {"dynamic": True}


def _robots_noindex(meta: dict) -> bool:
    v = meta.get("robots", "")
    s = js_str(v)
    if s is not None:
        return "noindex" in s.lower()
    return bool(re.search(r"\bindex\s*:\s*false", v))


def _path_of(url: str) -> str:
    try:
        return urlsplit(url).path.rstrip("/") or "/"
    except ValueError:
        return url


def next_app_pages(root: str, app: str) -> list[dict]:
    """Страницы App Router: свои метаданные, цепочка layout от ближайшего к корневому, файлы opengraph-image."""
    pages = []
    for dirpath, dirnames, filenames in os.walk(app):
        dirnames[:] = [d for d in dirnames if d not in LOCAL_SKIP and not d.startswith("_") and d != "api"]
        for f in filenames:
            if not PAGE_FILE.match(f):
                continue
            rel_dir = os.path.relpath(dirpath, app).replace("\\", "/")
            segs = [] if rel_dir == "." else rel_dir.split("/")
            route = "/" + "/".join(s for s in segs if not (s.startswith("(") and s.endswith(")")) and not s.startswith("@"))
            src = _read(os.path.join(dirpath, f))
            meta, kind = next_metadata(src)
            chain, og_file, d = [], False, dirpath
            while True:
                names = sorted(os.listdir(d))
                og_file = og_file or any(OG_FILE.match(x) for x in names)
                lf = next((x for x in names if LAYOUT_FILE.match(x)), None)
                if lf:
                    lmeta, _ = next_metadata(_read(os.path.join(d, lf)))
                    chain.append({"file": _rel(os.path.join(d, lf), root), "dir": d, "meta": lmeta or {}})
                if os.path.normpath(d) == os.path.normpath(app):
                    break
                d = os.path.dirname(d)
            pages.append({"route": route, "file": _rel(os.path.join(dirpath, f), root), "dir": dirpath,
                          "meta": meta or {}, "kind": kind, "src": src, "layouts": chain, "og_file": og_file})
    return pages


def resolve_next(page: dict) -> dict:
    """Итог для страницы так, как его соберёт Next: страница перекрывает layout ключ целиком."""
    own, layouts = page["meta"], page["layouts"]
    metas = [own] + [lay["meta"] for lay in layouts]
    res = {"dynamic": page["kind"] == "dynamic", "title_own": None}
    # title.template из layout действует на страницы ниже, но не на page.* в той же папке
    template = next((tt["template"] for lay in layouts if lay["dir"] != page["dir"]
                     and (tt := _title_of(lay["meta"])) and tt.get("template")), None)
    t = _title_of(own)
    if t and t.get("dynamic"):
        res["title"], res["dynamic"] = None, True
    elif t and (t.get("absolute") or t.get("value") or t.get("default")):
        val = t.get("absolute") or t.get("value") or t.get("default")
        res["title_own"] = val
        res["title"] = val if (t.get("absolute") or not template) else template.replace("%s", val)
    else:
        res["title"] = None
        for lay in layouts:
            lt = _title_of(lay["meta"])
            if not lt:
                continue
            if lt.get("dynamic"):
                res["dynamic"] = True
                break
            val = lt.get("value") or lt.get("default") or lt.get("absolute")
            if val:
                res["title"] = res["title_own"] = val
                break
    res["description"] = None
    for m in metas:
        if "description" in m:
            res["description"] = js_str(m["description"])
            res["dynamic"] = res["dynamic"] or res["description"] is None
            break
    res["canonical"] = res["canonical_from"] = None
    for name, m in [("page", own)] + [(lay["file"], lay["meta"]) for lay in layouts]:
        if m.get("alternates"):  # alternates страницы заменяет alternates layout целиком
            alt = js_obj(m["alternates"])
            if alt is None or "canonical" in alt:
                res["canonical"] = (js_str(alt["canonical"]) if alt else None) or "(выражение)"
                res["canonical_from"] = name
            break
    res["og_image"], res["og_url"] = page["og_file"], None
    for m in metas:
        if m.get("openGraph"):  # openGraph страницы заменяет openGraph layout целиком (NX5)
            og = js_obj(m["openGraph"])
            res["og_image"] = res["og_image"] or og is None or "images" in og
            res["og_url"] = js_str(og.get("url")) if og else None
            break
    rob = next((m for m in metas if m.get("robots")), None)
    res["noindex"] = (rob is not None and _robots_noindex(rob)) or \
        bool(re.search(r"<meta[^>]+name=[\"']robots[\"'][^>]+noindex", page["src"], re.I))
    res["h1"] = len(re.findall(r"<h1[\s>]", page["src"], re.I))
    if page["file"].endswith((".md", ".mdx")):
        res["h1"] += len(re.findall(r"^#\s", page["src"], re.M))
    return res


def file_pages(root: str, pdir: str) -> list[tuple[str, dict]]:
    """pages/ (Next Pages Router, Astro, Nuxt): title и description по коду — эвристика, итог «!», не «✗»."""
    out = []
    for dirpath, dirnames, filenames in os.walk(pdir):
        dirnames[:] = [d for d in dirnames if d not in LOCAL_SKIP and d != "api" and not d.startswith("_")]
        for f in sorted(filenames):
            if f.startswith(("_", "[...")) or not re.search(r"\.(tsx|jsx|js|ts|mdx|astro|vue|svelte)$", f):
                continue
            path = os.path.join(dirpath, f)
            src = _read(path)
            rel = os.path.relpath(path, pdir).replace("\\", "/").rsplit(".", 1)[0]
            route = "/" + re.sub(r"(^|/)index$", "", rel)
            title = desc = None
            dyn = False
            tm = re.search(r"<title[^>]*>(.*?)</title\s*>", src, re.S | re.I)
            hm = re.search(r"\buse(?:Head|SeoMeta)\s*\(\s*\{", src)
            hobj = js_obj(src[hm.end() - 1:]) if hm else None
            if tm:
                title = unescape(re.sub(r"\s+", " ", tm.group(1))).strip()
                if "{" in title:
                    title, dyn = None, True
            elif hobj and "title" in hobj:
                title = js_str(hobj["title"])
                dyn = dyn or title is None
            else:
                pm = re.search(r"<[A-Z][\w.]*\b[^>]*?\btitle\s*=\s*(?:\{\s*)?(['\"`])(.*?)\1", src, re.S)
                title = pm.group(2) if pm else None
            dm = re.search(r"<meta\b[^>]*name=[\"']description[\"'][^>]*content=[\"']([^\"']*)", src, re.I)
            if dm:
                desc = dm.group(1)
            elif hobj and "description" in hobj:
                desc = js_str(hobj["description"])
                dyn = dyn or desc is None
            else:
                pm = re.search(r"<[A-Z][\w.]*\b[^>]*?\bdescription\s*=\s*(?:\{\s*)?(['\"`])(.*?)\1", src, re.S)
                desc = pm.group(2) if pm else None
            out.append((route, {"title": title, "title_own": title, "description": desc, "dynamic": dyn,
                                "file": _rel(path, root), "soft": True,
                                "canonical": "canonical" in src, "og_image": "og:image" in src or "ogImage" in src,
                                "noindex": "noindex" in src.lower(),
                                "h1": len(re.findall(r"<h1[\s>]", src, re.I))}))
    return out


def next_version(root: str, pkg: str) -> tuple[int, int, str] | None:
    m = re.search(r"\"version\"\s*:\s*\"(\d+)\.(\d+)", _read(os.path.join(root, "node_modules", "next", "package.json")))
    if m:
        return int(m.group(1)), int(m.group(2)), "node_modules/next"
    m = re.search(r"\"node_modules/next\"\s*:\s*\{[^}]*?\"version\"\s*:\s*\"(\d+)\.(\d+)",
                  _read(os.path.join(root, "package-lock.json")))
    if m:
        return int(m.group(1)), int(m.group(2)), "package-lock.json"
    m = re.search(r"(?m)^\s+next:\s*\n\s+specifier:[^\n]*\n\s+version:\s*(\d+)\.(\d+)",
                  _read(os.path.join(root, "pnpm-lock.yaml")))
    if m:
        return int(m.group(1)), int(m.group(2)), "pnpm-lock.yaml"
    m = re.search(r"(?m)^\"?next@[^\n]*:\n\s+version:?\s+\"?(\d+)\.(\d+)", _read(os.path.join(root, "yarn.lock")))
    if m:
        return int(m.group(1)), int(m.group(2)), "yarn.lock"
    m = re.search(r"\"next\"\s*:\s*\"[~^>=<\s]*(\d+)\.(\d+)", pkg)
    if m:
        return int(m.group(1)), int(m.group(2)), "package.json, диапазон версий"
    return None


def local_nx1(root: str, pkg: str) -> None:
    if not re.search(r"\"next\"\s*:", pkg):
        return
    v = next_version(root, pkg)
    if not v:
        mark("·", "NX1", "Next.js есть, но версию не понял — посмотри lock-файл")
        return
    major, minor, src = v
    docs = os.path.isdir(os.path.join(root, "node_modules", "next", "dist", "docs"))
    nm = os.path.isdir(os.path.join(root, "node_modules"))
    if (major, minor) >= (16, 2):
        hint = ("доки есть в node_modules/next/dist/docs/ — API метаданных бери оттуда" if docs else
                "node_modules нет — попроси человека выполнить npm i (сам не ставь) или бери nextjs.org/docs "
                "своей версии и пометь «по сайту»" if not nm else
                "папки node_modules/next/dist/docs/ нет — проверь версию; пока бери nextjs.org/docs своей версии")
    else:
        hint = f"в этой версии доков в node_modules нет — бери nextjs.org/docs для Next {major}, не по памяти"
    mark("·", "NX1", f"Next {major}.{minor} ({src}): {hint}")


def local_robots(root: str, own_hosts: set[str], server: tuple[str | None, dict]) -> None:
    for rel in ("public/robots.txt", "static/robots.txt", "app/robots.txt", "src/app/robots.txt", "robots.txt"):
        path = os.path.join(root, rel)
        if not os.path.isfile(path):
            continue
        text = _read(path)
        rp = urllib.robotparser.RobotFileParser()
        rp.parse(text.splitlines())
        if not rp.can_fetch("beseo-any-bot", "https://example.com/"):
            mark("✗", "D1", f"{rel}: закрывает весь сайт для всех (Disallow: /) — так можно только на тестовом сервере")
        else:
            mark("✓", "D1", f"{rel}: главная открыта для роботов")
        maps = re.findall(r"(?im)^\s*sitemap:\s*(\S+)", text)
        mark("✓" if maps else "!", "D2", f"строка Sitemap: в {rel} {'есть' if maps else 'НЕТ'}")
        bad = [u for u in maps if is_preview(u, own_hosts)]
        if bad:
            mark("✗", "C6", f"{rel}: Sitemap ведёт на localhost или превью: " + short_list(bad))
        closed = [b for b in AI_SEARCH_BOTS if not rp.can_fetch(b, "https://example.com/")]
        unnamed = [b for b in AI_SEARCH_BOTS if not re.search(rf"(?im)^\s*user-agent:\s*{re.escape(b)}\s*$", text)]
        if closed:
            mark("!", "D3", f"закрыты AI-поисковики: {', '.join(closed)} — их ответы не сошлются на сайт")
        elif unnamed:
            mark("·", "D3", f"не упомянуты явно: {', '.join(unnamed)} — пускаются по общему правилу, это нормально")
        else:
            mark("✓", "D3", "AI-поисковики упомянуты явно и пущены")
        return
    for rel in ("app/robots.ts", "app/robots.js", "src/app/robots.ts", "src/app/robots.js"):
        path = os.path.join(root, rel)
        if not os.path.isfile(path):
            continue
        src = _read(path)
        if re.search(r"disallow\s*:\s*(?:\[\s*)?['\"`]/['\"`]", src, re.I):
            mark("✗", "D1", f"{rel}: похоже на Disallow: / — весь сайт закрыт; проверь, для каких роботов")
        else:
            mark("✓", "D1", f"{rel}: запрета на весь сайт не видно (по коду)")
        has_map = bool(re.search(r"\bsitemap\s*:", src))
        mark("✓" if has_map else "!", "D2", f"{rel}: поле sitemap {'есть' if has_map else 'НЕТ'}")
        missing = [b for b in AI_SEARCH_BOTS if b not in src]
        mark("·" if missing else "✓", "D3",
             f"не упомянуты явно: {', '.join(missing)} — пускаются по общему правилу" if missing
             else "AI-поисковики упомянуты явно")
        return
    fw, routes = server
    if routes.get("robots"):
        mark("?", "D1", f"robots.txt отдаёт сервер ({routes['robots']}) — D1–D3 проверь на сайте: "
                        "check_site.py <домен> или по запущенному у тебя http://localhost:<порт>")
        return
    if fw:
        mark("?", "D1", f"файла robots.txt нет, а сайт серверный ({fw}) — robots может отдавать код, маршрута "
                        "/robots.txt не нашёл; проверь на сайте или по http://localhost:<порт>")
        return
    mark("!", "D1", "robots.txt нет ни в public/, ни как app/robots.ts (всё открыто). Шаблон — knowledge/templates/robots.txt")
    mark("!", "D2", "строки Sitemap: нет — нет и robots.txt")


def local_sitemap(root: str, pkg: str, own_hosts: set[str], server: tuple[str | None, dict]) -> None:
    for rel in ("public/sitemap.xml", "public/sitemap-index.xml", "public/sitemap_index.xml", "static/sitemap.xml",
                "app/sitemap.xml", "src/app/sitemap.xml", "sitemap.xml"):
        path = os.path.join(root, rel)
        if os.path.isfile(path):
            urls = re.findall(r"<loc>\s*([^<\s]+)\s*</loc>", _read(path))
            mark("✓" if urls else "✗", "D7", f"{rel}: {len(urls)} адресов")
            bad = [u for u in urls if is_preview(u, own_hosts)]
            if bad:
                mark("✗", "C6", "в карте адреса localhost или превью: " + short_list(bad))
            return
    for rel in ("app/sitemap.ts", "app/sitemap.js", "src/app/sitemap.ts", "src/app/sitemap.js"):
        if os.path.isfile(os.path.join(root, rel)):
            src = _read(os.path.join(root, rel))
            bad = [u for u in re.findall(r"https?://[^\s'\"`]+", src) if is_preview(u, own_hosts)]
            if bad:
                mark("✗", "C6", f"{rel}: адреса localhost или превью: " + short_list(bad))
            mark("✓", "D7", f"{rel}: карта соберётся при сборке — сами адреса проверь после выкладки")
            return
    for rel in ("next-sitemap.config.js", "next-sitemap.config.mjs", "next-sitemap.config.cjs"):
        if os.path.isfile(os.path.join(root, rel)):
            mark("✓", "D7", f"{rel}: карта появится после сборки (next-sitemap)")
            return
    if re.search(r"\"@astrojs/sitemap\"|\"@nuxtjs/sitemap\"|\"vite-plugin-sitemap\"", pkg):
        mark("✓", "D7", "карту соберёт плагин при сборке (package.json) — адреса проверь после выкладки")
        return
    fw, routes = server
    if routes.get("sitemap"):
        mark("?", "D7", f"карту отдаёт сервер ({routes['sitemap']}) — проверь на сайте: check_site.py <домен> "
                        "или по запущенному у тебя http://localhost:<порт>")
        return
    if fw:
        mark("?", "D7", f"файла карты нет, а сайт серверный ({fw}) — карту может отдавать код, маршрута /sitemap.xml "
                        "не нашёл; проверь на сайте или по http://localhost:<порт>")
        return
    mark("✗", "D7", "карты сайта нет: ни public/sitemap.xml, ни app/sitemap.ts — поисковику не из чего взять "
                    "список страниц. Шаблон — knowledge/templates/meta.md (app/sitemap.ts)")


def _lang_somewhere(root: str) -> bool | None:
    """Есть ли lang у <html> там, где его собирают не в App Router. None — не нашёл, где собирается <html>."""
    cands = []
    for d in ("pages", "src/pages"):
        p = os.path.join(root, d)
        if os.path.isdir(p):
            cands += [os.path.join(p, f) for f in os.listdir(p) if f.startswith("_document")]
    for d in ("src/layouts", "layouts", "src/components/layout", "src/components"):
        p = os.path.join(root, d)
        if os.path.isdir(p):
            cands += [os.path.join(p, f) for f in os.listdir(p) if f.endswith((".astro", ".tsx", ".jsx", ".vue"))]
    cands += [os.path.join(root, f) for f in ("src/app.html", "index.html", "nuxt.config.ts", "nuxt.config.js")]
    seen_html = False
    for c in cands:
        src = _read(c)
        if re.search(r"<(?:html|Html)\b[^>]*\blang\s*=|htmlAttrs\s*:\s*\{[^}]*\blang\s*:", src):
            return True
        seen_html = seen_html or bool(re.search(r"<(?:html|Html)\b", src))
    return False if seen_html else None


def local_checks(root: str) -> None:
    root = os.path.abspath(root)
    print(f"\n{root} (по коду, в сеть не хожу)")
    if not os.path.isdir(root):
        mark("✗", "A1", "папки нет — проверь путь")
        return
    pkg = _read(os.path.join(root, "package.json"))
    app = next((os.path.join(root, d) for d in ("app", "src/app") if os.path.isdir(os.path.join(root, d))), None)
    if app and not any(PAGE_FILE.match(f) for _, _, fs in os.walk(app) for f in fs):
        app = None  # папка app/ без page.* — не App Router
    root_layout = next((os.path.join(app, f) for f in os.listdir(app) if LAYOUT_FILE.match(f)), None) if app else None
    lsrc = _read(root_layout) if root_layout else ""
    bm = re.search(r"metadataBase\s*:\s*new\s+URL\(\s*['\"`]([^'\"`]+)", lsrc)
    base = bm.group(1) if bm else None
    own_hosts = {host_of(base)} - {""} if base and not is_preview(base, set()) else set()

    server = server_site(root) if not app else (None, {})
    local_nx1(root, pkg)
    local_robots(root, own_hosts, server)
    local_sitemap(root, pkg, own_hosts, server)
    if base and is_preview(base, set()):
        mark("✗", "C6", f"metadataBase → {base}: canonical и og:url уйдут на localhost или превью")

    found: dict[str, list[tuple[str, str]]] = {k: [] for k in ("B5", "E1", "E2", "E3", "E4", "AC1", "G1", "C6")}
    pages: list[tuple[str, dict]] = []
    kind = ""
    pdir = next((os.path.join(root, d) for d in ("pages", "src/pages") if os.path.isdir(os.path.join(root, d))), None)
    if app:
        kind = "App Router"
        if root_layout and not re.search(r"<html\b[^>]*\blang\s*=", lsrc):
            found["E4"].append(("✗", f"{_rel(root_layout, root)}: нет <html lang>"))
        layout_canon: set[str] = set()
        for p in next_app_pages(root, app):
            r = resolve_next(p)
            r["file"] = p["file"]
            pages.append((p["route"], r))
            where = f"{p['route']} ({p['file']})"
            route_n = p["route"].rstrip("/") or "/"
            can = r["canonical"]
            if r["canonical_from"] and r["canonical_from"] != "page":
                layout_canon.add(r["canonical_from"])
            if can is None:
                found["E3"].append(("!", f"{where}: нет canonical"))
            elif can != "(выражение)" and "[" not in route_n and _path_of(can) != route_n:
                why = f" — унаследован из {r['canonical_from']}" if r["canonical_from"] != "page" else ""
                found["E3"].append(("✗", f"{where}: canonical → {can}{why}"))
            if r["og_url"] and is_preview(r["og_url"], own_hosts):
                found["C6"].append(("✗", f"{where}: og:url → {r['og_url']}"))
            if not r["og_image"]:
                found["G1"].append(("!", f"{where}: нет og:image (ни openGraph.images, ни файла opengraph-image)"))
            if r["noindex"]:
                found["B5"].append(("✗", f"{where}: noindex в metadata.robots"))
            if r["h1"] != 1:
                found["AC1"].append(("!", f"{where}: h1 в файле страницы — {r['h1']} (может жить в компоненте)"))
        if layout_canon:
            mark("✗", "NX4", f"canonical задан в {', '.join(sorted(layout_canon))} — его унаследуют все страницы "
                             "без своего canonical. Перенеси в каждую страницу")
    elif pdir:
        kind = "pages/ — по коду, примерно"
        pages = file_pages(root, pdir)
        lang = _lang_somewhere(root)
        if lang is False:
            found["E4"].append(("✗", "нет lang у <html> (_document, layout или index.html)"))
        elif lang is None:
            found["E4"].append(("!", "не нашёл, где собирается <html> — проверь lang глазами"))
        for route, r in pages:
            where = f"{route} ({r['file']})"
            if not r["canonical"]:
                found["E3"].append(("!", f"{where}: canonical в файле не видно (может быть в общем компоненте)"))
            if not r["og_image"]:
                found["G1"].append(("!", f"{where}: og:image в файле не видно"))
            if r["noindex"]:
                found["B5"].append(("✗", f"{where}: noindex"))
    else:
        kind = "HTML-файлы"
        for rel_dir in ("", "public", "static", "src"):
            d = os.path.join(root, rel_dir)
            if not os.path.isdir(d):
                continue
            for f in sorted(os.listdir(d)):
                if not f.endswith((".html", ".htm")) or re.match(r"(google[0-9a-f]+|yandex_[0-9a-f]+)\.html$", f):
                    continue
                pr = parse(_read(os.path.join(d, f)))
                route = _rel(os.path.join(d, f), root)
                pages.append((route, {"title": pr["title"], "title_own": pr["title"], "description": pr["description"],
                                      "dynamic": False, "file": route}))
                if not pr["lang"]:
                    found["E4"].append(("✗", f"{route}: нет <html lang>"))
                if pr["viewport"] is None:
                    found["E4"].append(("!", f"{route}: нет meta viewport"))
                if pr["canonical"] is None:
                    found["E3"].append(("!", f"{route}: нет canonical"))
                elif is_preview(pr["canonical"], own_hosts):
                    found["C6"].append(("✗", f"{route}: canonical → {pr['canonical']}"))
                if pr["og_url"] and is_preview(pr["og_url"], own_hosts):
                    found["C6"].append(("✗", f"{route}: og:url → {pr['og_url']}"))
                if not pr["og_image"]:
                    found["G1"].append(("!", f"{route}: нет og:image"))
                if "noindex" in pr["robots"].lower():
                    found["B5"].append(("✗", f"{route}: noindex"))
                if pr["h1"] != 1:
                    found["AC1"].append(("!", f"{route}: h1 — {pr['h1']}"))

    if not pages and server[0]:
        mark("?", "A1", f"страницы собирает сервер ({server[0]}) — проверка по коду здесь не применима, нули в итоге "
                        "не значат «чисто». Проверь по запущенному сайту: check_site.py http://localhost:<порт> "
                        "или по домену")
    elif not pages:
        mark("?", "A1", "страниц не нашёл (нет app/**/page.*, pages/ и HTML-файлов) — нули в итоге не значат «чисто»: "
                        "title, description и OG проверь по коду глазами или по запущенному сайту")
    else:
        titles: dict[str, list[str]] = {}
        descs: dict[str, list[str]] = {}
        for route, r in pages:
            if r.get("title"):
                titles.setdefault(r["title"], []).append(route)
            if r.get("description"):
                descs.setdefault(r["description"], []).append(route)
        for route, r in pages:
            where = f"{route} ({r['file']})" if r.get("file") and r["file"] != route else route
            miss = "!" if r.get("dynamic") or r.get("soft") else "✗"
            hint = f" — {DYN}" if r.get("dynamic") else (" в файле (может быть в общем компоненте)" if r.get("soft") else "")
            t = r.get("title")
            if not t:
                found["E1"].append((miss, f"{where}: нет title{hint}"))
            else:
                if is_generic_title(t) or is_generic_title(r.get("title_own")):
                    found["E1"].append(("✗", f"{where}: title «{t}» — шаблонный, не говорит, о чём страница"))
                elif len(titles.get(t, [])) > 1:
                    found["E1"].append(("!", f"{where}: такой же title ещё на {len(titles[t]) - 1} стр."))
                if len(t) > 60:
                    found["E1"].append(("!", f"{where}: {len(t)} зн. (ориентир, не лимит)"))
            dsc = r.get("description")
            if not dsc:
                found["E2"].append((miss, f"{where}: нет description{hint}"))
            else:
                if len(descs.get(dsc, [])) > 1:
                    found["E2"].append(("!", f"{where}: такое же description ещё на {len(descs[dsc]) - 1} стр."))
                if len(dsc) > 160:
                    found["E2"].append(("!", f"{where}: {len(dsc)} зн. (ориентир, не лимит)"))
        print(f"\nстраницы в коде ({kind}): {len(pages)}")
        ok_text = {
            "B5": "noindex нет", "E1": "title есть, свой и разный", "E2": "description есть и разные",
            "E3": "canonical на себя", "E4": "<html lang> есть" + (", viewport Next ставит сам" if app else ""),
            "AC1": "один h1 в файле страницы (доступность, не SEO)", "G1": "og:image задан",
            "C6": "нет localhost и превью в canonical и og:url",
        }
        report_found(found, ok_text)
    mark("·", "M1", "это проверка по коду. Ответ каждой страницы карты, 404 и текст без JavaScript — запусти сайт у "
                    "себя и проверь check_site.py http://localhost:<порт>; переходы http→https и www и скорость — "
                    "только на боевом: check_site.py <домен>")


# ─── Telegram ────────────────────────────────────────────────────────────────

def tg_bot(username: str) -> None:
    username = username.lstrip("@")
    print(f"\nt.me/{username}")
    code, _, html = fetch(f"https://t.me/{username}")
    if code == 0:
        net_fail("TG1 TG3", f"https://t.me/{username}", html)
        return
    if code != 200:
        mark("!", "TG1", f"t.me/{username} → {code} {html[:60] if code == 0 else ''}".rstrip())
        return
    p = parse(html)
    title = (p["og_title"] or "").strip()
    desc = (p["og_description"] or "").strip()
    mark("✓" if title else "✗", "TG1", f"имя бота (og:title): «{title}»" if title else "имя бота не видно на t.me")
    if not desc or re.search(r"you can contact @", desc, re.I):
        mark("!", "TG3", "короткое описание не заполнено — на t.me стоит текст Telegram по умолчанию")
    elif len(desc) > 120:
        mark("!", "TG3", f"описание {len(desc)} символов — короткое описание бота до 120")
    else:
        mark("✓", "TG3", f"короткое описание ({len(desc)} симв.): «{desc}»")


def tg_channel(name: str) -> None:
    name = name.lstrip("@")
    print(f"\nt.me/s/{name}")
    code, h, html = fetch(f"https://t.me/s/{name}")
    posts = len(re.findall(r"tgme_widget_message_wrap", html)) if code else 0
    if code == 0:
        net_fail("TG5", f"https://t.me/s/{name}", html)
    elif code == 200 and posts:
        mark("✓", "TG5", f"публичная лента открывается, постов на странице: {posts}")
    elif code in (301, 302):
        mark("✗", "TG5", f"t.me/s/{name} → {code} {h.get('location', '')} — канал не публичный или нет @username")
    else:
        mark("!", "TG5", f"t.me/s/{name} → {code}, постов не видно")


def miniapp_host(host: str) -> None:
    host = host.replace("https://", "").replace("http://", "").strip("/")
    print(f"\n{host} (Mini App)")
    code, h, html = fetch(f"https://{host}/")
    if code == 0:
        net_fail("TG7", f"https://{host}/", html)
        return
    meta_noindex = "noindex" in (parse(html)["robots"].lower() if html else "")
    if "noindex" in h.get("x-robots-tag", "").lower():
        mark("✓", "TG7", f"X-Robots-Tag: {h.get('x-robots-tag')}")
    elif meta_noindex:
        mark("!", "TG7", "noindex только в meta robots — надёжнее заголовок X-Robots-Tag: noindex на весь хост")
    else:
        mark("!", "TG7", f"{host} → {code}, нет X-Robots-Tag: noindex — страницы Mini App могут попасть в поиск")


# ─── запуск ──────────────────────────────────────────────────────────────────

def main() -> int:
    global SHORT, TIMEOUT, MAX_TIME, HOST_HEADER
    ap = argparse.ArgumentParser(
        prog="check_site.py",
        description="BeSEO: живая проверка SEO сайта и карточек Telegram; до выкладки — по сайту, запущенному у тебя "
                    "(http://localhost:8000), или по коду (--local). Только чтение. "
                    "Строки помечены ID пунктов чек-листа knowledge/checklist/INDEX.md: ✓ в порядке, ! посмотреть, "
                    "✗ сломано, · справка, ? не проверено (адрес не ответил или проверить можно только на сайте).",
        epilog="Код выхода: 0 — нет ✗, 1 — есть ✗ (находки, а не поломка скрипта), 2 — не указан ни домен, ни --local, "
               "ни флаг Telegram. Адреса без ответа — в блоке «сеть» в конце: это не проблема сайта, перепроверь позже.",
    )
    ap.add_argument("domains", nargs="*",
                    help="домены без https:// (example.com example.ru) или сайт, запущенный у тебя, — адрес со схемой "
                         "и портом (http://localhost:8000): те же пункты, кроме http→https, www и взаимности hreflang")
    ap.add_argument("--local", metavar="PATH",
                    help="проверить по коду в папке PATH (robots, карта, мета-теги); в сеть не ходит")
    ap.add_argument("--host", metavar="ДОМЕН",
                    help="с локальным адресом: представиться сайту боевым доменом (заголовок Host) — для сайтов, "
                         "которые выбирают язык, robots.txt и карту по домену. Например: http://127.0.0.1:8000 --host example.com")
    ap.add_argument("--short", action="store_true", help="печатать только проблемы и итог")
    ap.add_argument("--indexnow-key", metavar="KEY", help="проверить файл ключа IndexNow /KEY.txt (пункт L1)")
    ap.add_argument("--max-pages", type=int, default=200, metavar="N",
                    help="сколько страниц карты проверять (по умолчанию 200)")
    ap.add_argument("--timeout", type=float, default=TIMEOUT, metavar="СЕК",
                    help=f"сколько ждать один ответ (по умолчанию {int(TIMEOUT)})")
    ap.add_argument("--max-time", type=float, default=MAX_TIME, metavar="СЕК",
                    help=f"предел на проверку страниц карты одного домена (по умолчанию {int(MAX_TIME)})")
    ap.add_argument("--tg-bot", metavar="USERNAME", help="бот: имя и короткое описание на t.me (TG1, TG3)")
    ap.add_argument("--tg-channel", metavar="NAME", help="канал: публичная лента t.me/s/NAME (TG5)")
    ap.add_argument("--miniapp-host", metavar="HOST", help="хост Mini App: заголовок X-Robots-Tag: noindex (TG7)")
    args = ap.parse_args()
    SHORT = args.short
    HOST_HEADER = (args.host or "").replace("https://", "").replace("http://", "").strip("/") or None
    TIMEOUT, MAX_TIME = max(1.0, args.timeout), max(10.0, args.max_time)

    domains = [a.strip() for a in args.domains if a.strip().strip("/")]
    if not domains and not args.local and not (args.tg_bot or args.tg_channel or args.miniapp_host):
        ap.print_help()
        return 2

    if args.local:
        print("═══ SEO по коду")
        local_checks(args.local)

    page_line = ""
    if domains:
        print("═══ SEO")
        own_hosts = set()
        for a in domains:
            _, d, local = target_of(a)
            if not local:
                bare = d[4:] if d.startswith("www.") else d
                own_hosts |= {bare, f"www.{bare}"}
        pages: dict[str, dict] = {}
        todo = 0
        for a in domains:
            todo += site_checks(a, args.indexnow_key, max(1, args.max_pages), own_hosts, pages)
        parsed = len(pages)
        progress(f"разбираю страницы: {parsed}")
        page_checks(pages, own_hosts, todo)
        if todo:
            page_line = f"   страниц разобрано {parsed} из {todo}"

    if args.tg_bot or args.tg_channel or args.miniapp_host:
        print("\n═══ Telegram")
        if args.tg_bot:
            tg_bot(args.tg_bot)
        if args.tg_channel:
            tg_channel(args.tg_channel)
        if args.miniapp_host:
            miniapp_host(args.miniapp_host)

    if NET:
        print(f"\n═══ сеть: адресов без ответа — {len(NET)} (таймаут или обрыв связи; это не находка на сайте)")
        for items, url, err in NET[:SHOW_MAX * 2]:
            print(f"  ? [{items}] {url} — {err}")
        if len(NET) > SHOW_MAX * 2:
            print(f"  … и ещё {len(NET) - SHOW_MAX * 2}")
        if any(re.search(r"10061|refused", e, re.I) for _, _, e in NET):
            print("  Отказ в подключении: сайт по этому адресу не запущен или порт другой — запусти его и повтори.")
        print("  Пункты в скобках по этим адресам не проверены. Повтори позже той же командой; "
              "сайт медленный — добавь --timeout 20.")
        print("  Опять не ответил, а в браузере сайт открывается — возможно, твоя сеть не достаёт до сервера "
              "(провайдер, VPN, страна). Запусти с другой машины, скрипту нужен только Python: "
              "ssh <сервер> 'python3 - <домен> --short' < check_site.py")
    print(f"\nитог: ✓ {totals['✓']}   ! {totals['!']}   ✗ {totals['✗']}   ? {totals['?']} (не проверено){page_line}"
          "   (пункты — knowledge/checklist/INDEX.md)")
    if totals["✗"]:
        print("код выхода 1: нашлись ✗ — это находки, а не поломка скрипта")
    return 1 if totals["✗"] else 0


if __name__ == "__main__":
    sys.exit(main())
