"""Проверка ссылок в .md комплекта: файл по ссылке есть, «раздел N» есть в файле.

  python tests/check_links.py          # из корня комплекта
  python tests/check_links.py ПАПКА

Ловит два вида поломок:
  - [текст](путь/файл.md) — файла нет;
  - [файл.md](файл.md), раздел 2.5 (или «разделы 1 и 13») — в файле нет заголовка «## 2.5».
Внешние ссылки (http, https, mailto) и якоря (#…) не проверяет. Папки на точку (.git, .github) пропускает.
Код выхода: 0 — всё на месте, 1 — есть битые.
"""
from __future__ import annotations

import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
LINK = re.compile(r"\]\(([^)\s]+)\)")
# "[file.md](file.md), раздел 2.5" / "разделы 1 и 13" / "разделы 5, 6, 14"
SECREF = re.compile(r"\]\(([^)\s]+\.md)\)\s*,\s*раздел(?:ы)?\s+([\d.]+(?:\s*(?:,|и|–)\s*[\d.]+)*)")


def md_files(root: str):
    for dp, dn, fn in os.walk(root):
        dn[:] = sorted(d for d in dn if not d.startswith("."))
        for f in sorted(fn):
            if f.endswith(".md"):
                yield dp, os.path.join(dp, f)


def check(root: str = ROOT) -> tuple[list[tuple[str, str]], list[tuple[str, str, str]]]:
    """Вернёт (битые ссылки, ссылки на несуществующий раздел)."""
    bad: list[tuple[str, str]] = []
    secbad: list[tuple[str, str, str]] = []
    for dp, p in md_files(root):
        with open(p, encoding="utf-8") as fh:
            text = fh.read()
        rel = os.path.relpath(p, root).replace(os.sep, "/")
        for m in LINK.finditer(text):
            t = m.group(1)
            if t.startswith(("http://", "https://", "mailto:", "#")):
                continue
            path = t.split("#")[0]
            if path and not os.path.exists(os.path.normpath(os.path.join(dp, path))):
                bad.append((rel, t))
        for m in SECREF.finditer(text):
            target = os.path.normpath(os.path.join(dp, m.group(1)))
            if not os.path.exists(target):
                continue  # уже в bad
            with open(target, encoding="utf-8") as fh:
                heads = fh.read()
            for n in re.findall(r"[\d.]+", m.group(2)):
                n = n.rstrip(".")
                if not re.search(r"^#{2,4}\s+" + re.escape(n) + r"[.\s]", heads, re.M):
                    secbad.append((rel, m.group(1), n))
    return bad, secbad


def main() -> int:
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    root = sys.argv[1] if len(sys.argv) > 1 else ROOT
    bad, secbad = check(root)
    print("битые ссылки:", len(bad))
    for f, t in bad:
        print(f"  {f}: {t}")
    print("нет такого раздела:", len(secbad))
    for f, t, n in secbad:
        print(f"  {f}: {t}, раздел {n}")
    return 1 if bad or secbad else 0


if __name__ == "__main__":
    sys.exit(main())
