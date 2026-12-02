# Шаблон: мета-теги, Open Graph, canonical, hreflang

> Мета-теги — строки в `<head>` страницы. На самой странице их не видно, но из них поисковик берёт заголовок и описание для выдачи, а Telegram — превью ссылки.
> Ниже: что ставить, пример HTML, заметки для Next.js App Router и для Vite SPA. На 02.12.2026. Пункты чек-листа — группы [E](../checklist/E-meta.md), [F](../checklist/F-hreflang.md), [G](../checklist/G-previews.md), [NX](../checklist/NX-nextjs.md).

## 1. Что ставить на каждую страницу, которая должна быть в поиске

| Тег | Зачем | Правило |
|---|---|---|
| `<html lang="ru">` | Язык страницы | Совпадает с языком текста |
| `<title>` | Заголовок в выдаче и во вкладке | У каждой страницы свой, главное в начале, бренд в конце. Ориентир — около 50–60 знаков. **Это не лимит:** у Google нет предела длины, он обрезает по ширине экрана |
| `<meta name="description">` | Описание под заголовком в выдаче | У каждой страницы своё. Ориентир — около 140–160 знаков, главное в первой половине. **Лимита нет:** обрезка зависит от устройства, а Google часто пишет сниппет сам |
| `<link rel="canonical">` | Главный адрес страницы — защита от дублей вида `?utm=…` | Указывает на саму себя. Полный адрес, тот же хост, что в карте сайта |
| `<link rel="alternate" hreflang>` | Языковые версии страницы | На себя, на все другие версии и `x-default`. Именно в `<head>`: Яндекс hreflang из карты сайта не читает |
| `og:*` (Open Graph) | Превью ссылки в Telegram, VK, Slack, Facebook | Картинка около 1200×630, полный адрес |
| `twitter:card` | Превью в X | `summary_large_image` |
| `<meta name="robots" content="noindex">` | Убрать страницу из поиска | Только на служебных и тестовых страницах |

`x-default` — версия для всех, чей язык ты не поддерживаешь. Обычно английская.

## 2. Пример: русская страница цен двуязычного сайта

Русская версия — `example.ru/pricing`, английская — `example.com/pricing` (она же `x-default`).

```html
<!doctype html>
<html lang="ru">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">

  <title>Цены на субтитры для Reels и Shorts — Example</title>
  <meta name="description" content="Бесплатный тариф на 10 минут видео в месяц. Pro — без водяного знака и с экспортом в 4K. Отмена подписки в один клик.">
  <link rel="canonical" href="https://example.ru/pricing">

  <!-- Языковые версии: себя, все остальные и x-default. Этот же блок — на английской версии -->
  <link rel="alternate" hreflang="ru" href="https://example.ru/pricing">
  <link rel="alternate" hreflang="en" href="https://example.com/pricing">
  <link rel="alternate" hreflang="x-default" href="https://example.com/pricing">

  <!-- Превью в Telegram, VK, Slack -->
  <meta property="og:type" content="website">
  <meta property="og:site_name" content="Example">
  <meta property="og:title" content="Цены на субтитры для Reels и Shorts">
  <meta property="og:description" content="Бесплатный тариф и Pro без водяного знака.">
  <meta property="og:url" content="https://example.ru/pricing">
  <meta property="og:image" content="https://example.ru/og/pricing-ru.png">
  <meta property="og:image:width" content="1200">
  <meta property="og:image:height" content="630">
  <meta property="og:locale" content="ru_RU">
  <meta property="og:locale:alternate" content="en_US">

  <!-- Превью в X -->
  <meta name="twitter:card" content="summary_large_image">
  <meta name="twitter:title" content="Цены на субтитры для Reels и Shorts">
  <meta name="twitter:description" content="Бесплатный тариф и Pro без водяного знака.">
  <meta name="twitter:image" content="https://example.ru/og/pricing-ru.png">
</head>
```

Коды подтверждения консолей ставь **только на главную** и только те, что тебе выдали:

```html
<meta name="yandex-verification" content="КОД_ИЗ_ВЕБМАСТЕРА">
<meta name="msvalidate.01" content="КОД_ИЗ_BING">
```

Мета-тег Google нужен лишь для ресурса «URL-префикс». Доменный ресурс подтверждается через DNS, см. [../seo/consoles.md](../seo/consoles.md).

## 3. Частые ошибки

| Ошибка | Что будет | Как надо |
|---|---|---|
| canonical со всех страниц на главную | Все страницы — «дубли главной», в индексе одна | canonical каждой страницы — на неё саму |
| canonical на версию на другом языке | Эта версия выпадет из индекса | canonical — всегда на свою языковую версию |
| hreflang только в одну сторону | Поисковик игнорирует связку | Одинаковый блок на всех версиях |
| `en-UK` | Неверный код, тег не работает | `en-GB`. Язык — по ISO 639-1, регион — по ISO 3166-1 |
| Автоматический редирект по IP или языку браузера на внутренних страницах | Робот видит только одну версию | Редирект можно только с корня, плюс видимый переключатель языка |
| Один title на весь сайт | Страницы конкурируют друг с другом | Уникальный title у каждой |
| Очень длинный description | Часть может не влезть на экран — лимита при этом нет | Главное — в первой половине; длина около 140–160 знаков как ориентир. `check_site.py` даёт «!», а не ошибку |
| `og:image="/og.png"` (относительный адрес) | Превью без картинки | `https://example.com/og.png` |
| `noindex` в исходном HTML, который потом убирает скрипт | Google может вообще не рендерить страницу | Решай про `noindex` на сервере |

## 4. Если Next.js (App Router)

**Сначала доки своей версии.** Metadata API менялся от версии к версии, поэтому агент берёт API из доков, а не из памяти. Где они:

- Next 16.2 и новее — в `node_modules/next/dist/docs/` (с 16.3 Next ещё и сам ведёт блок в `AGENTS.md`). Папки `node_modules` нет — агент сам не ставит зависимости: просит человека выполнить `npm i` или берёт nextjs.org/docs своей версии с пометкой «по сайту».
- Ниже 16.2 — в `node_modules` доков нет: документация на nextjs.org для своей мажорной версии.

Версию и есть ли доки, показывает строка `[NX1]` у `python scripts/check_site.py --local .`. Подробно — [NX1](../checklist/NX-nextjs.md).

Корневой layout — общее для всех страниц:

```ts
// app/layout.tsx
import type { Metadata } from 'next'

export const metadata: Metadata = {
  metadataBase: new URL('https://example.com'),          // относительные адреса станут полными
  title: { default: 'Example — субтитры для вертикальных видео', template: '%s — Example' },
  description: 'Субтитры для Reels, Shorts и TikTok за пару минут, прямо в браузере.',
  openGraph: { siteName: 'Example', type: 'website' },
  twitter: { card: 'summary_large_image' },
  verification: { yandex: 'КОД', other: { 'msvalidate.01': 'КОД' } },
  // alternates.canonical здесь НЕ задавай: его унаследуют все страницы
}
```

Страница — своё название, canonical и языки:

```ts
// app/[lang]/pricing/page.tsx
import type { Metadata } from 'next'

type Props = { params: Promise<{ lang: 'ru' | 'en' }> }

export async function generateMetadata({ params }: Props): Promise<Metadata> {
  const { lang } = await params
  return {
    title: lang === 'ru' ? 'Цены' : 'Pricing',
    description: lang === 'ru' ? 'Бесплатный тариф и Pro без водяного знака.' : 'Free plan and Pro without watermark.',
    alternates: {
      canonical: `/${lang}/pricing`,
      languages: { ru: '/ru/pricing', en: '/en/pricing', 'x-default': '/en/pricing' },
    },
    openGraph: {
      siteName: 'Example',            // повторяем: openGraph страницы целиком заменяет openGraph из layout
      type: 'website',
      url: `/${lang}/pricing`,
      locale: lang === 'ru' ? 'ru_RU' : 'en_US',
      images: ['/og/pricing.png'],
    },
  }
}
```

Если языки на разных доменах, в `languages` пиши полные адреса: `{ ru: 'https://example.ru/pricing', en: 'https://example.com/pricing' }`.

Подвохи Next.js:

| Подвох | Что делать |
|---|---|
| `alternates.canonical` из layout наследуется всеми дочерними страницами | canonical и `languages` — только на уровне страницы (NX4) |
| `openGraph` страницы целиком заменяет `openGraph` из layout, поля не сливаются | Повторяй общие поля или собери их в одну функцию (NX5) |
| Если `generateMetadata` ждёт данные (база, API), Next 15.2+ может отдать мета-теги в `<body>` после основного HTML. В `<head>` они попадают только для ботов из списка `htmlLimitedBots`. AI-ботов (GPTBot, OAI-SearchBot, ClaudeBot, PerplexityBot) в этом списке нет — по исходнику Next | Метаданные публичных страниц делай статическими, без запросов. Или задай `htmlLimitedBots` в `next.config`: свой список **заменяет** встроенный, поэтому впиши и стандартных ботов (NX2) |
| В карте сайта Next не добавляет текущий язык в `alternates.languages` сам | Перечисляй все языки, включая текущий (пример ниже, NX3) |
| `next-sitemap` и самописные генераторы | Не нужны: есть встроенные `app/robots.ts`, `app/sitemap.ts`, `opengraph-image.tsx` |

robots.txt и карта сайта средствами Next:

```ts
// app/robots.ts
import type { MetadataRoute } from 'next'

const PRIVATE = ['/api/', '/app/', '/dashboard/', '/auth/']

export default function robots(): MetadataRoute.Robots {
  return {
    rules: [
      { userAgent: '*', allow: '/', disallow: PRIVATE },
      { userAgent: ['OAI-SearchBot', 'PerplexityBot', 'Claude-SearchBot'], allow: '/', disallow: PRIVATE },
    ],
    sitemap: 'https://example.com/sitemap.xml',
  }
}
```

`Clean-param` для Яндекса: с **Next 16.3** у правила в `robots.ts` есть поле `other` для нестандартных директив, документация прямо называет среди них Clean-param. Точный формат поля сверь с доками своей версии (где они — NX1). На Next ниже 16.3 — статический `public/robots.txt` по шаблону [robots.txt](robots.txt) вместо `robots.ts` или «Настройка GET-параметров» в Яндекс Вебмастере.

```ts
// app/sitemap.ts
import type { MetadataRoute } from 'next'

const LANGS = ['ru', 'en'] as const
const PAGES = ['', '/pricing', '/features']
const UPDATED = '2026-12-01' // меняй, когда правишь текст, а не на каждой сборке

export default function sitemap(): MetadataRoute.Sitemap {
  return PAGES.flatMap((p) =>
    LANGS.map((lang) => ({
      url: `https://example.com/${lang}${p}`,
      lastModified: UPDATED,
      alternates: {
        languages: Object.fromEntries(LANGS.map((l) => [l, `https://example.com/${l}${p}`])),
      },
    })),
  )
}
```

`priority` и `changefreq` Google игнорирует — не трать на них время.

## 5. Vite SPA: нужен пререндер

Проблема: обычное Vite-приложение отдаёт один `index.html` с пустым `<div id="root">` и одним title на все адреса. Текст рисует скрипт. AI-боты видят пустую страницу, Google рендерит с задержкой. Пререндер — сборка готового HTML для каждой публичной страницы заранее, при билде.

Варианты, от простого к сложному:

| Вариант | Когда подходит | Заметка |
|---|---|---|
| React Router в режиме фреймворка: `prerender` + `ssr: false` | Приложение уже на React Router | Готовый HTML для перечисленных адресов, остальное работает как SPA |
| `vite-prerender-plugin` | SPA без роутера-фреймворка | Функция `prerender()` возвращает HTML и `head` (title, meta) для каждого адреса |
| TanStack Start с опцией `prerender` | Проект на TanStack | Статический пререндер есть в самом фреймворке |
| Вынести маркетинговые страницы на Next.js или Astro | Публичных страниц много, будет блог | Само приложение может остаться SPA |

Не используй: `react-snap` (заброшен с 2022 года) и dynamic rendering — отдельную версию для ботов (Google называет это временным обходным путём).

Пример для React Router:

```ts
// react-router.config.ts — сверь с докой своей версии React Router
import type { Config } from '@react-router/dev/config'

export default {
  ssr: false,
  prerender: ['/', '/pricing', '/features', '/ru', '/ru/pricing', '/ru/features'],
} satisfies Config
```

Ещё для SPA:
- адреса через History API (`/pricing`), а не `/#/pricing`;
- ссылки — обычные `<a href>`, а не `onClick` с переходом;
- хостинг часто отдаёт `index.html` с кодом 200 на любой адрес. Мусорный адрес должен отдавать 404. Если хостинг не умеет — ставь `noindex` на экран «не найдено»;
- мета-теги каждой страницы должны попасть в пререндеренный HTML. В React 19 теги `<title>` и `<meta>` из компонента сами поднимаются в `<head>`, отдельная библиотека для этого обычно не нужна.

Типичные грабли: само приложение (редактор за логином) — SPA, и это нормально. А справку или блог тоже рисует скрипт, и робот видит десяток слов вместо статьи. Правило: всё, что должно находиться в поиске, отдаёт сервер или пререндер (пункт B1).

## 6. Проверка

| Что | Команда или действие | Кто |
|---|---|---|
| title, description, canonical, hreflang, слова в HTML | `python scripts/check_site.py example.com example.ru` | агент |
| Что видит AI-бот без JavaScript (bash) | `curl -sL -A "Mozilla/5.0 (compatible; GPTBot/1.0)" https://example.com/pricing \| grep -iE "<title>\|<h1\|description"` | агент |
| То же в PowerShell | `curl.exe -sL -A "Mozilla/5.0 (compatible; GPTBot/1.0)" https://example.com/pricing \| Select-String -Pattern "<title>","<h1","description"` | агент |
| Превью ссылки | Вставить ссылку в Telegram | ты |
| Lighthouse SEO | `npx lighthouse https://example.com --only-categories=seo` (ставит пакет — только с твоего разрешения) | агент |

## Источники

- Google, title в выдаче (лимита длины нет): https://developers.google.com/search/docs/appearance/title-link
- Google, описание (snippet, лимита нет): https://developers.google.com/search/docs/appearance/snippet
- Google, языковые версии (hreflang): https://developers.google.com/search/docs/specialty/international/localized-versions
- Google, основы JavaScript SEO (noindex, soft 404, History API): https://developers.google.com/search/docs/crawling-indexing/javascript/javascript-seo-basics
- Google, dynamic rendering как обходной путь: https://developers.google.com/search/docs/crawling-indexing/javascript/dynamic-rendering
- Google, карта сайта: https://developers.google.com/search/docs/crawling-indexing/sitemaps/build-sitemap
- Яндекс, альтернативные ссылки: https://yandex.ru/support/webmaster/yandex-indexing/locale-pages.html
- Open Graph: https://ogp.me
- Next.js и AI-агенты (доки в node_modules, AGENTS.md): https://nextjs.org/docs/app/guides/ai-agents
- Next.js, generateMetadata (streaming metadata, htmlLimitedBots): https://nextjs.org/docs/app/api-reference/functions/generate-metadata
- Next.js, robots.ts (поле `other`, с 16.3): https://nextjs.org/docs/app/api-reference/file-conventions/metadata/robots
- Next.js, sitemap: https://nextjs.org/docs/app/api-reference/file-conventions/metadata/sitemap
- Next.js, список HTML-limited ботов: https://github.com/vercel/next.js/blob/canary/packages/next/src/shared/lib/router/utils/html-bots.ts
- React, компонент title (React 19 поднимает в head): https://react.dev/reference/react-dom/components/title
- React Router, пререндер: https://reactrouter.com/how-to/pre-rendering
- TanStack Start, статический пререндер: https://tanstack.com/start/latest/docs/framework/react/guide/static-prerendering
- vite-prerender-plugin: https://github.com/preactjs/vite-prerender-plugin
