# E. Мета-теги

> Из title и description поисковик собирает заголовок и описание в выдаче. Шаблоны и подвохи — [../templates/meta.md](../templates/meta.md). Как писать сами тексты под запрос — [../seo/geo-and-intents.md](../seo/geo-and-intents.md), раздел 7. Оглавление — [INDEX.md](INDEX.md).

### E1 · Свой title у каждой страницы (длина — ориентир, не лимит) · важно · скрипт
- **Кто:** агент; тексты утверждаешь ты.
- **Как проверить:** `check_site.py` — строка `[E1]`: нет title — ✗; шаблонный title («Home», «Главная», «Create Next App») — ✗; одинаковый title на нескольких страницах — !; длиннее 60 знаков — ! с пометкой «ориентир». До выкладки — `check_site.py --local .` по коду.
- **Как исправить:** уникальный title, главное слово в начале, бренд в конце. Около 50–60 знаков — **ориентир**: у Google нет лимита длины, он обрезает по ширине экрана. Длинный title — не ошибка, если главное в начале.
- **Источник:** Dd6GTxNx1pS п.5, DfNIU0IoPzL, DffCJaHMZ0v п.6, DfbxFTrjwJV; Google, title links.

### E2 · Своё description у каждой страницы (длина — ориентир) · средне · скрипт
- **Кто:** агент; тексты утверждаешь ты.
- **Как проверить:** `check_site.py` — строка `[E2]`: нет description — ✗; повтор — !; длиннее 160 знаков — ! с пометкой «ориентир».
- **Как исправить:** своё описание у каждой страницы, главное в первой половине. Около 140–160 знаков — ориентир: лимита нет, обрезка зависит от устройства, и Google часто пишет сниппет сам.
- **Источник:** Dd6GTxNx1pS п.6, DfNIU0IoPzL, DffCJaHMZ0v п.6, DfbxFTrjwJV; Google, snippet.

### E3 · canonical на саму себя · важно · скрипт
- **Кто:** агент.
- **Как проверить:** `check_site.py` — строка `[E3]`: canonical есть и указывает на саму страницу, полный адрес, тот же хост, что в карте.
- **Как исправить:** `<link rel="canonical" href="https://example.com/pricing">` на каждой странице. Next.js — NX4.
- **Источник:** Dd6GTxNx1pS п.4.

### E4 · `<html lang>` и viewport · средне · скрипт
- **Кто:** агент.
- **Как проверить:** `check_site.py` — строка `[E4]`: `lang` совпадает с языком страницы, есть `<meta name="viewport">`.
- **Как исправить:** `<html lang="ru">`, `<meta name="viewport" content="width=device-width, initial-scale=1">`.
- **Источник:** исследование.

## Источники
- Google, title links (лимита нет): https://developers.google.com/search/docs/appearance/title-link
- Google, snippet (лимита нет): https://developers.google.com/search/docs/appearance/snippet
