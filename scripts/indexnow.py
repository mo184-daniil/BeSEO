#!/usr/bin/env python3
"""BeSEO: сообщить поисковикам IndexNow (Bing, Яндекс, Seznam, Naver и другим) о страницах сайта — после выкладки.

Примеры (PowerShell и bash одинаково):
    python scripts/indexnow.py example.com --key KEY                    # показать, что уйдёт (ничего не отправляет)
    python scripts/indexnow.py example.com example.ru --key KEY --send  # отправить

Ключ — любая строка из 8–128 символов (латинские буквы, цифры, дефис). Сгенерировать:
    python -c "import secrets; print(secrets.token_hex(16))"
Сайт должен отдавать файл https://<домен>/<ключ>.txt с этим ключом внутри — без него поисковик откажет.
Ключ не секретный: его и так видит любой, кто откроет файл.

Адреса берутся из живой карты сайта (sitemap.xml, или та, что указана в robots.txt) — ровно то, что сайт отдаёт сейчас.

Зачем: Google IndexNow не читает (ему — карта сайта и Search Console), а Bing и Яндекс читают.
Без IndexNow новая страница может ждать обхода неделями. Слать после каждой выкладки, где поменялись страницы.

Ответы: 200 или 202 — принято; 400 — неверный запрос; 403 — ключ не найден или не совпал;
422 — адреса не с этого домена или ключ не по формату; 429 — слишком часто, подожди.
Каждый запрос к сайту ждёт до 20 секунд, не ответил — ещё одна попытка. Сайт так и не ответил — скрипт так и пишет
(«сайт не ответил, повтори позже»): это сеть или таймаут, а не «нет файла».
Нужен только Python 3.10+, без сторонних библиотек.
"""
from __future__ import annotations

import argparse
import json
import re
import sys
import time
import urllib.error
import urllib.request

for _stream in (sys.stdout, sys.stderr):  # консоль Windows по умолчанию не печатает ✓ и ✗; построчно — вывод виден сразу
    if hasattr(_stream, "reconfigure"):
        _stream.reconfigure(encoding="utf-8", errors="replace", line_buffering=True)

ENDPOINT = "https://api.indexnow.org/indexnow"  # общий адрес: сам раздаёт всем поисковикам IndexNow
UA = "beseo-indexnow/1.0"
ANSWERS = {200: "принято", 202: "принято, ключ ещё проверяется", 400: "неверный запрос",
           403: "ключ не найден или не совпал", 405: "неверный метод запроса",
           422: "адреса не с этого домена или ключ не по формату", 429: "слишком часто, подожди"}


TIMEOUT = 20  # секунд на один запрос к сайту


def get(url: str, tries: int = 2) -> tuple[int, str]:
    """(код, тело). Код 0 — сайт не ответил ни с одной попытки (сеть, TLS, таймаут); тогда тело — текст ошибки."""
    err = ""
    for attempt in range(tries):
        if attempt:
            time.sleep(2.0)
        req = urllib.request.Request(url, headers={"User-Agent": UA})
        try:
            with urllib.request.urlopen(req, timeout=TIMEOUT) as r:
                return r.status, r.read().decode("utf-8", "replace")
        except urllib.error.HTTPError as e:
            return e.code, ""
        except Exception as e:  # сеть, TLS, таймаут — пробуем ещё раз
            err = str(e)
    return 0, err


def no_answer(d: str, what: str, err: str) -> str:
    if re.search(r"getaddrinfo|Name or service not known|nodename nor servname|name resolution", err, re.I):
        return f"? {d}: домен не нашёлся (DNS) — проверь, как он написан; написан верно — повтори позже"
    return (f"? {d}: сайт не ответил на запрос {what} (две попытки по {TIMEOUT} с: {err[:60]}) — "
            "это сеть или таймаут, а не «нет файла»; повтори позже")


def sitemap_urls(d: str, explicit: str | None) -> tuple[int, str, list[str], int]:
    """(код карты, текст ошибки, адреса, сколько вложенных карт не ответило)."""
    url = explicit
    if not url:
        _, robots = get(f"https://{d}/robots.txt")
        m = re.search(r"(?im)^\s*sitemap:\s*(\S+)", robots or "")
        url = m.group(1) if m else f"https://{d}/sitemap.xml"
    code, smap = get(url)
    if code == 0:
        return 0, smap, [], 0
    urls = re.findall(r"<loc>\s*([^<\s]+)\s*</loc>", smap)
    silent = 0
    if "<sitemapindex" in smap:  # индекс карт: берём адреса из вложенных карт
        nested: list[str] = []
        for sub in urls[:50]:
            c, s = get(sub)
            silent += c == 0
            nested += re.findall(r"<loc>\s*([^<\s]+)\s*</loc>", s) if c else []
        urls = nested
    return code, "", urls, silent


def main() -> int:
    ap = argparse.ArgumentParser(
        prog="indexnow.py",
        description="BeSEO: отправить адреса из карты сайта в IndexNow (Bing, Яндекс и др.). "
                    "Без --send только показывает, что уйдёт.",
        epilog="Код выхода: 0 — всё хорошо, 1 — была ошибка, 2 — не указан домен или ключ.",
    )
    ap.add_argument("domains", nargs="*", help="домены без https://, например example.com")
    ap.add_argument("--key", help="ключ IndexNow (8–128 символов); файл /KEY.txt должен лежать на сайте")
    ap.add_argument("--sitemap", metavar="URL", help="адрес карты сайта, если она не в /sitemap.xml и не в robots.txt")
    ap.add_argument("--send", action="store_true", help="действительно отправить (без флага — только показать)")
    args = ap.parse_args()

    domains = [a.replace("https://", "").replace("http://", "").strip("/") for a in args.domains]
    if not domains or not args.key:
        ap.print_help()
        return 2
    key = args.key
    if not re.fullmatch(r"[A-Za-z0-9-]{8,128}", key):
        print("✗ ключ должен быть 8–128 символов: латинские буквы, цифры, дефис")
        return 2

    errors = 0
    for d in domains:
        code, body = get(f"https://{d}/{key}.txt")
        if code == 0:
            print(no_answer(d, f"/{key}.txt", body))
            errors += 1
            continue
        if code == 404:
            print(f"✗ {d}: /{key}.txt отвечает 404 — файла с ключом нет, сначала выложи его")
            errors += 1
            continue
        if code != 200:
            print(f"✗ {d}: /{key}.txt отвечает {code} — файл с ключом должен отвечать 200")
            errors += 1
            continue
        if body.strip() != key:
            print(f"✗ {d}: /{key}.txt есть, но в нём не этот ключ — проверь --key и содержимое файла")
            errors += 1
            continue
        code, err, urls, silent = sitemap_urls(d, args.sitemap)
        if code == 0:
            print(no_answer(d, "карты сайта", err))
            errors += 1
            continue
        urls = [u for u in urls if re.match(rf"https?://(www\.)?{re.escape(d)}(/|$)", u)]
        if not urls:
            why = f", вложенных карт не ответило: {silent} — повтори позже" if silent else ""
            print(f"✗ {d}: в карте сайта нет адресов этого домена (код {code}{why})")
            errors += 1
            continue
        if silent:
            print(f"? {d}: вложенных карт не ответило: {silent} — в списке не все адреса, повтори позже")
        print(f"{d}: {len(urls)} адресов")
        for u in urls[:50]:
            print("   ", u)
        if len(urls) > 50:
            print(f"    … и ещё {len(urls) - 50}")
        if not args.send:
            continue
        payload = json.dumps({"host": d, "key": key, "keyLocation": f"https://{d}/{key}.txt",
                              "urlList": urls[:10000]}).encode()
        req = urllib.request.Request(ENDPOINT, data=payload, method="POST",
                                     headers={"Content-Type": "application/json; charset=utf-8", "User-Agent": UA})
        try:
            with urllib.request.urlopen(req, timeout=30) as r:
                print(f"  ✓ {r.status}: {ANSWERS.get(r.status, 'ответ получен')}")
        except urllib.error.HTTPError as e:
            print(f"  ✗ {e.code}: {ANSWERS.get(e.code, 'отказ')} {e.read()[:200]!r}")
            errors += 1
        except Exception as e:  # сеть
            print(f"  ✗ нет ответа: {e}")
            errors += 1
    if not args.send:
        print("\nНичего не отправлено. Отправить: добавь --send")
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main())
