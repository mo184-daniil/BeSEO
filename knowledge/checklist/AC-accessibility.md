# AC. Доступность — не влияет на позиции

> Эти пункты часто подают как SEO. Google прямо пишет обратное: идеального числа заголовков нет, а порядок заголовков для Поиска не важен. Делай их для людей и экранных читалок (программ, которые читают страницу вслух незрячим), а не ради позиций. Оглавление — [INDEX.md](INDEX.md).

### AC1 · Один понятный `<h1>` · мелочь · скрипт
- **Кто:** агент.
- **Как проверить:** `check_site.py` — строка `[AC1]` с пометкой «доступность, не SEO»: ноль или несколько h1 — «!».
- **Как исправить:** один главный заголовок, который говорит, о чём страница. Google: «no magical, ideal amount of headings».
- **Источник:** Dd6GTxNx1pS п.7, DfNIU0IoPzL, DfbxFTrjwJV (подавали как SEO); Google, SEO Starter Guide (опровергает).

### AC2 · Заголовки по порядку h1 → h2 → h3 · мелочь · агент
- **Кто:** агент.
- **Как проверить:** Lighthouse, проверка heading-order в разделе «Доступность» (`npx lighthouse <адрес>` ставит пакет — с твоего разрешения).
- **Как исправить:** без прыжков с h1 на h4. Для Поиска порядок не важен («from Google Search perspective, it doesn't matter if you're using them out of order»), для читалок — важен.
- **Источник:** Dd6GTxNx1pS п.8 (подавал как SEO); Google, SEO Starter Guide.

## Источники
- Google, SEO Starter Guide: https://developers.google.com/search/docs/fundamentals/seo-starter-guide
