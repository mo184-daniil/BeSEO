# D. robots.txt и карта сайта

> robots.txt говорит роботам, куда можно. Карта сайта — список страниц, которые ты хочешь видеть в поиске. Шаблон — [../templates/robots.txt](../templates/robots.txt). Оглавление — [INDEX.md](INDEX.md).

### D1 · robots.txt: публичное открыто, служебное закрыто, нет `Disallow: /` · важно · скрипт
- **Кто:** агент.
- **Как проверить:** `check_site.py` — строка `[D1]` (код ответа и нет ли `Disallow: /` для всех). Вручную: `curl -s https://example.com/robots.txt`.
- **Как исправить:** по шаблону: публичное открыто, `/api`, `/app`, `/dashboard`, `/auth` закрыты, CSS и JS не закрыты. `Disallow: /` — только на тестовом сервере.
- **Источник:** Dd6GTxNx1pS п.2, DfNIU0IoPzL, DffCJaHMZ0v п.3.

### D2 · Строка `Sitemap:` в robots.txt · средне · скрипт
- **Кто:** агент.
- **Как проверить:** `check_site.py` — строка `[D2]`.
- **Как исправить:** добавить `Sitemap: https://example.com/sitemap.xml` в конец robots.txt.
- **Источник:** Google, robots.txt.

### D3 · AI-поисковики пущены явно · средне · скрипт
- **Кто:** агент.
- **Как проверить:** `check_site.py` — строка `[D3]`: OAI-SearchBot, PerplexityBot, Claude-SearchBot не закрыты (закрыты — «!»). Не упомянуты, но пускаются по общему правилу — «·», это не проблема; явная группа — по желанию.
- **Как исправить:** отдельная группа в robots.txt по шаблону. Это боты **поиска** (ответы со ссылкой на тебя), а не обучения.
- **Источник:** DfCFnGSDZ0J н.2, DfbxFTrjwJV м.2; документация OpenAI, Perplexity, Anthropic.

### D4 · Disallow повторён в каждой группе User-agent · средне · агент
- **Кто:** агент.
- **Как проверить:** чтение robots.txt: в каждой группе `User-agent` свои `Disallow` служебных путей.
- **Как исправить:** повторить Disallow. У Google действует одна, самая точная группа: правила `*` к боту со своей группой не применяются. YandexAdditional общие правила тоже не читает.
- **Источник:** Google, robots.txt; Яндекс, роботы.

### D5 · Решение про ботов обучения, Google-Extended и YandexAdditional · средне · человек
- **Кто:** ты решаешь, агент расписывает варианты.
- **Как проверить:** решение записано в `.beseo/plan.md`.
- **Как исправить:** GPTBot и ClaudeBot — боты обучения, на поиск запрет не влияет. **Google-Extended** — шире: ограничивает обучение **и** grounding (ответы с опорой на сайт) в генеративных продуктах Google, кроме Поиска; на Поиск и AI Overviews не влияет, но из ответов приложений Gemini сайт может пропасть. **YandexAdditional** сам сайт не обходит: ограничивает показ уже проиндексированного в ответах YandexGPT и Алисы. Для нового сервиса запрет обычно минус.
- **Источник:** Google, gen-ai-controls (страница от 24.11.2026); Яндекс, роботы.

### D6 · Адреса с метками (UTM) склеены · средне · агент
- **Кто:** агент (robots.txt) или ты (Вебмастер).
- **Зачем:** продвижение (этап 4) приведёт людей по ссылкам с метками — без склейки Яндекс видит дубли.
- **Как проверить:**
  1. Настроено одно из двух: `Clean-param` в robots.txt или «Настройка GET-параметров» в Яндекс Вебмастере.
  2. **Полнота:** найди в коде параметры адреса, которые сайт сам ставит или читает, кроме UTM: `ref`, `from`, `promo`, `source` и т.п. Поиск по коду: `URLSearchParams(…).get(`, `searchParams.get(`, `request.query_params`, `request.args.get(`, `req.query.`, `$_GET[`. Каждый такой параметр либо есть в `Clean-param`, либо осознанно нет: он меняет содержимое страницы (язык, фильтр, номер страницы).
- **Как исправить:** строка `Clean-param` из шаблона [robots.txt](../templates/robots.txt) (раздел про Яндекс), в неё дописать свои параметры из п. 2. Либо инструмент Вебмастера (с 12.12.2025). Выбери одно место.
- **Источник:** Яндекс, Clean-param.

### D7 · sitemap.xml со всеми индексируемыми страницами · важно · скрипт
- **Кто:** агент.
- **Как проверить:** `check_site.py` — строка `[D7]`: карта отвечает 200, число адресов равно числу публичных страниц (включая справку и статьи).
- **Как исправить:** карта собирается на лету из списка страниц, а не лежит файлом — тогда новые страницы попадают туда сами. Next.js — пункт NX3.
- **Источник:** Dd6GTxNx1pS п.1, DfNIU0IoPzL, DffCJaHMZ0v п.3, DfbxFTrjwJV.

### D8 · В карте только главные адреса с кодом 200 · важно · скрипт
- **Кто:** агент.
- **Как проверить:** `check_site.py` — строка `[D8]` у каждой страницы карты: 200 без перехода. ✓ — только если ответили все; часть не ответила — `? [D8] проверено N из M, без ответа K` (сеть, перепроверь позже).
- **Как исправить:** убрать из карты `/app`, редиректы, страницы с noindex, неглавные адреса (с другим canonical).
- **Источник:** исследование.

### D9 · Честный `<lastmod>` · мелочь · агент
- **Кто:** агент.
- **Как проверить:** дата в карте не равна дате сборки у всех страниц сразу.
- **Как исправить:** `<lastmod>` меняется при правке текста. `priority` и `changefreq` Google игнорирует — не нужны.
- **Источник:** Google, карта сайта.

## Источники
- Google, robots.txt: https://developers.google.com/search/docs/crawling-indexing/robots/create-robots-txt
- Google, карта сайта (priority и changefreq игнорируются): https://developers.google.com/search/docs/crawling-indexing/sitemaps/build-sitemap
- Google, Google-Extended: https://developers.google.com/search/docs/fundamentals/gen-ai-controls
- Яндекс, роботы: https://yandex.ru/support/webmaster/ru/robot-workings/check-yandex-robots
- Яндекс, Clean-param: https://yandex.ru/support/webmaster/robot-workings/clean-param.html
- OpenAI, боты: https://developers.openai.com/api/docs/bots
- Perplexity, краулеры: https://docs.perplexity.ai/docs/resources/perplexity-crawlers
