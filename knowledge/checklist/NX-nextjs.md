# NX. Если Next.js

> Пункты только для сайтов на Next.js. Сайт не на Next — пропусти группу. Подробности и код — [../templates/meta.md](../templates/meta.md), раздел 4, и [../templates/json-ld.md](../templates/json-ld.md), раздел 7. Оглавление — [INDEX.md](INDEX.md).

### NX1 · API метаданных — из доков своей версии, не по памяти · важно · агент
- **Кто:** агент.
- **Как проверить:** точная версия — в `node_modules/next/package.json` или в lock-файле; в `package.json` только диапазон (`^15.2.2`). `check_site.py --local` печатает строку `[NX1]`: версия и есть ли доки в `node_modules`. Агент сослался на доки своей версии, а не на память.
- **Как исправить:** Metadata API менялся от версии к версии. Где брать доки:
  - **16.2 и новее, `node_modules` есть** — в `node_modules/next/dist/docs/`. С 16.3 Next ещё и сам ведёт блок в `AGENTS.md`.
  - **16.2 и новее, `node_modules` нет** (свежий клон, зависимости не ставили) — сам не ставь. Попроси человека выполнить `npm i` (или `pnpm i`, `yarn` — по lock-файлу). Ждать некогда — бери nextjs.org/docs своей версии и пометь в отчёте «по сайту, не по node_modules».
  - **Ниже 16.2** — в `node_modules` доков нет вовсе. Бери документацию на nextjs.org для своей мажорной версии, не по памяти.
  - **Next.js нет в `package.json`** — вся группа NX «не относится».
- **Источник:** Next.js, AI agents guide.

### NX2 · Метаданные публичных страниц статические (htmlLimitedBots) · важно · агент
- **Кто:** агент.
- **Как проверить:** `curl -s https://example.com/pricing` — `<title>` внутри `<head>`, а не в `<body>`.
- **Как исправить:** если `generateMetadata` ждёт базу или API, Next 15.2+ может отдать мета-теги в `<body>`; в `<head>` они попадут только для ботов из `htmlLimitedBots`, а AI-ботов (GPTBot, OAI-SearchBot, ClaudeBot, PerplexityBot) там нет. Делай метаданные публичных страниц статическими или задай свой `htmlLimitedBots` — он **заменяет** встроенный список.
- **Источник:** Next.js, generateMetadata; исходник `html-bots.ts`.

### NX3 · `app/robots.ts` и `app/sitemap.ts`, все языки в alternates · средне · агент
- **Кто:** агент.
- **Как проверить:** `curl -s https://example.com/sitemap.xml` — в `alternates` каждого адреса перечислены все языки, включая текущий.
- **Как исправить:** встроенные файлы вместо `next-sitemap`. Next не добавляет текущий язык сам — перечисляй. `Clean-param`: с 16.3 — поле `other` у правила в `robots.ts` (формат сверь с доками версии), ниже 16.3 — статический `public/robots.txt`.
- **Источник:** Next.js, sitemap, robots.

### NX4 · canonical не в layout · важно · скрипт
- **Кто:** агент.
- **Как проверить:** `check_site.py` по 3–5 страницам — строка `[E3]`: canonical у всех разный и на себя.
- **Как исправить:** `alternates.canonical` и `languages` — только на уровне страницы. Из layout их унаследуют все страницы.
- **Источник:** исследование.

### NX5 · openGraph страницы повторяет общие поля layout · мелочь · агент
- **Кто:** агент.
- **Как проверить:** `curl -s https://example.com/pricing` — есть `og:site_name`.
- **Как исправить:** `openGraph` страницы целиком заменяет `openGraph` из layout, поля не сливаются. Повторяй общие поля или собери их в одну функцию.
- **Источник:** Next.js, generateMetadata.

### NX6 · JSON-LD: `<` заменён на `\u003c`, типы из schema-dts · средне · агент
- **Кто:** агент.
- **Как проверить:** в коде JSON-LD стоит `.replace(/</g, '\\u003c')`; сборка проходит без ошибок типов.
- **Как исправить:** символ `<` внутри JSON заменять на `\u003c` всегда — иначе текст с `</script>` может сломать страницу. Типы — пакет `schema-dts`.
- **Источник:** Next.js, JSON-LD; schema-dts.

## Источники
- Next.js и AI-агенты: https://nextjs.org/docs/app/guides/ai-agents
- Next.js, generateMetadata: https://nextjs.org/docs/app/api-reference/functions/generate-metadata
- Next.js, robots: https://nextjs.org/docs/app/api-reference/file-conventions/metadata/robots
- Next.js, sitemap: https://nextjs.org/docs/app/api-reference/file-conventions/metadata/sitemap
- Next.js, список HTML-limited ботов: https://github.com/vercel/next.js/blob/canary/packages/next/src/shared/lib/router/utils/html-bots.ts
- schema-dts: https://github.com/google/schema-dts
