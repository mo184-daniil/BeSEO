# B. Робот видит текст

> Главная беда вайбкод-сайтов: сайт рисует JavaScript, а роботы ChatGPT, Claude и Perplexity JavaScript не выполняют. Для них страница пустая. Оглавление — [INDEX.md](INDEX.md).

### B1 · Текст есть в HTML без JavaScript (и в справке, и в блоге) · важно · скрипт
- **Кто:** агент.
- **Как проверить:** `python scripts/check_site.py example.com` — строка `[B1] в HTML N слов` (меньше 30 — ✗, меньше 80 — !; пороги — эвристика). У проекта свой порог тонкой страницы — строка `- порог слов: 150` в `.beseo/decisions.md` или флаг `--min-words 150`. Вручную: `curl -sL -A "Mozilla/5.0 (compatible; GPTBot/1.0)" https://example.com/` — в ответе виден текст страницы, а не пустой `<div id="root">`.
- **Как исправить:** серверная отрисовка (Next.js, Astro) или пререндер при сборке (B2). Всё, что должно находиться в поиске (справка, блог, страницы под запросы), отдаёт сервер. Приложение за логином может остаться SPA.
- **Источник:** Dd6GTxNx1pS Л2, DfNIU0IoPzL; Google, JavaScript SEO; Vercel, 12.2024 (боты ChatGPT, Claude, Perplexity не выполняют JS).

### B2 · Vite SPA: пререндер, а не react-snap и не версия для ботов · важно · агент
- **Когда пропустить:** сайт не на Vite SPA.
- **Кто:** агент.
- **Как проверить:** то же, что B1.
- **Как исправить:** React Router в режиме фреймворка (`prerender`) или `vite-prerender-plugin`; варианты — [../templates/meta.md](../templates/meta.md), раздел 5. Не `react-snap` (заброшен с 2022 года) и не dynamic rendering (отдельная версия для ботов — Google называет это обходным путём).
- **Источник:** DfNIU0IoPzL; Google, dynamic rendering.

### B3 · Адреса через History API, без `#/` · важно · агент
- **Кто:** агент.
- **Как проверить:** в адресной строке нет `#/`: `/pricing`, а не `/#/pricing`.
- **Как исправить:** перевести роутер в режим History API (browser history). Яндекс прямо просит не использовать фрагменты в адресах.
- **Источник:** Dd6GTxNx1pS Л3; Яндекс, индексирование AJAX.

### B4 · Ссылки — обычные `<a href>` · средне · агент
- **Кто:** агент.
- **Как проверить:** в HTML страницы есть `<a href="/…">` на все разделы; переход не только через `onClick`.
- **Как исправить:** заменить кнопки-переходы на ссылки (в React — компонент ссылки роутера, он рисует `<a href>`).
- **Источник:** Google, JavaScript SEO.

### B5 · noindex выключен на публичных страницах · важно · скрипт
- **Кто:** агент.
- **Как проверить:** `check_site.py` — строка `[B5]` у каждой страницы карты. И в HTML (`<meta name="robots">`), и в заголовке ответа `X-Robots-Tag`.
- **Как исправить:** убрать `noindex` с публичных страниц. Решать про `noindex` на сервере: если его убирает скрипт, Google может страницу вообще не рендерить.
- **Источник:** Dd6GTxNx1pS п.3; Google, JavaScript SEO.

## Источники
- Google, основы JavaScript SEO: https://developers.google.com/search/docs/crawling-indexing/javascript/javascript-seo-basics
- Google, dynamic rendering: https://developers.google.com/search/docs/crawling-indexing/javascript/dynamic-rendering
- Яндекс, индексирование AJAX: https://yandex.ru/support/webmaster/ru/robot-workings/ajax-indexing
- Vercel, The rise of the AI crawler: https://vercel.com/blog/the-rise-of-the-ai-crawler
