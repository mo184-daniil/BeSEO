# Шаблон: JSON-LD (структурированные данные)

> JSON-LD — блок `<script type="application/ld+json">` в HTML. Посетитель его не видит, а поисковик читает: как называется компания, где логотип, что за продукт, кто автор статьи. Это помогает поисковику понять сайт.
> **Сразу о главном:** расширенный сниппет приложения (звёзды и цена в выдаче) Google показывает, только если в разметке есть `aggregateRating` или `review` — то есть настоящие отзывы. Без них у нового продукта не будет ни звёзд, ни цены. Разметка от этого не становится ошибкой, но и чуда не даёт.
> Для AI-поиска Google разметка не обязательна (его гайд, 05.2026). Делай её ради понятности, а не ради «магии». На 02.12.2026. Пункты чек-листа — группа [H](../checklist/H-structured-data.md).

## 1. Правила

| Правило | Почему |
|---|---|
| Только правда и только то, что видно на странице | Разметка «про невидимое» нарушает правила Google |
| Цены в JSON-LD = цены на странице тарифов. Валюта — как на этом домене (RUB на .ru, USD на .com) | Расхождение — повод не доверять разметке |
| Цены берутся из того же места в коде, что рисует страницу тарифов | Тогда при смене тарифа JSON-LD поменяется сам и не разъедется |
| `aggregateRating` и `review` — только из настоящих отзывов, которые видны на сайте | Выдуманный рейтинг — ручные санкции Google. И это обман людей |
| `FAQPage` — только если на странице есть видимый блок вопросов | Расширенного сниппета за FAQ нет с 07.05.2026. Не ставь ради выдачи |
| `HowTo` не ставить | Сниппет снят в 2023 году |
| Абсолютные адреса: `https://example.com/logo.png`, а не `/logo.png` | Робот может не собрать относительный адрес |
| Никогда не дописывай в разметку то, чего нет: рейтинг, число отзывов, цену «от», автора-эксперта | Это ложные данные. Агент `seo-fixer` такие правки не делает |

## 2. Что куда ставить

| Тип | Страница | Что нужно у Google | Что даёт |
|---|---|---|---|
| `Organization` | главная | обязательных полей нет; `logo` не меньше 112×112 | логотип, связь с соцсетями |
| `WebSite` | главная | `name`, `url` | имя сайта в выдаче (`alternateName` — запасные варианты) |
| `SoftwareApplication` или `WebApplication` | главная или страница продукта | `name`, `offers.price` **и обязательно** `aggregateRating` или `review` | звёзды и цена — только при настоящих отзывах. Без них расширенного сниппета нет |
| `Article` / `BlogPosting` | статья, пост блога | обязательных полей нет; рекомендованы `headline`, `image`, `datePublished`, `dateModified`, `author` | понятный автор и даты |
| `BreadcrumbList` | вложенные страницы | список шагов «Главная → Раздел → Страница» | хлебные крошки в выдаче — **только на десктопе** |

`WebApplication` — разновидность `SoftwareApplication` для сервисов в браузере. Google понимает оба.

## 3. Главная: Organization и WebSite

```html
<script type="application/ld+json">
{
  "@context": "https://schema.org",
  "@graph": [
    {
      "@type": "Organization",
      "@id": "https://example.com/#organization",
      "name": "Example",
      "url": "https://example.com/",
      "logo": "https://example.com/logo-512.png",
      "sameAs": [
        "https://t.me/example",
        "https://www.youtube.com/@example",
        "https://x.com/example"
      ]
    },
    {
      "@type": "WebSite",
      "@id": "https://example.com/#website",
      "name": "Example",
      "alternateName": ["Example App"],
      "url": "https://example.com/",
      "inLanguage": "en",
      "publisher": { "@id": "https://example.com/#organization" }
    }
  ]
}
</script>
```

`@graph` — несколько объектов в одном блоке. `@id` — внутренняя ссылка: «издатель сайта — вот эта организация». `sameAs` — только реальные профили, которые ты ведёшь.

## 4. Продукт: SoftwareApplication с тарифами

Ставь, если хочешь, чтобы машины понимали, что это за продукт и сколько он стоит. Но помни: **без настоящих отзывов звёзд и цены в выдаче не будет** (раздел 2).

```html
<script type="application/ld+json">
{
  "@context": "https://schema.org",
  "@type": "WebApplication",
  "name": "Example",
  "url": "https://example.com/",
  "description": "Субтитры для вертикальных видео за пару минут, прямо в браузере.",
  "applicationCategory": "MultimediaApplication",
  "operatingSystem": "Web",
  "publisher": { "@id": "https://example.com/#organization" },
  "offers": [
    { "@type": "Offer", "name": "Free", "price": "0",  "priceCurrency": "USD", "url": "https://example.com/pricing" },
    { "@type": "Offer", "name": "Pro",  "price": "12", "priceCurrency": "USD", "url": "https://example.com/pricing" }
  ]
}
</script>
```

- Есть бесплатный тариф — у него `"price": "0"`.
- Несколько тарифов — массив `Offer`. По Schema.org это правильно. Как Google показывает несколько цен в сниппете — [не проверено], в его документации это не описано.
- Подписка: цена — за тот период, который написан на странице цен. Уточнить период можно через `priceSpecification`. По Schema.org это валидно, использует ли поле Google — [не проверено].
- На русском домене — тот же блок с `"priceCurrency": "RUB"` и рублёвыми ценами со страницы тарифов.

Рейтинг добавляй, **только** когда на сайте есть настоящие отзывы и их число совпадает:

```json
"aggregateRating": { "@type": "AggregateRating", "ratingValue": "4.7", "ratingCount": "38" }
```

Нет отзывов — не добавляй рейтинг вовсе. Тогда расширенного сниппета приложения не будет: ни звёзд, ни цены. Это нормально для нового продукта. Где честно собрать первые отзывы — [../promo/leads.md](../promo/leads.md).

## 5. Статья: Article или BlogPosting

Для статей блога и библиотеки материалов. Автор и даты — настоящие.

```html
<script type="application/ld+json">
{
  "@context": "https://schema.org",
  "@type": "BlogPosting",
  "headline": "Как сделать субтитры для Reels за 5 минут",
  "image": ["https://example.com/blog/subtitles-reels/cover-1200x630.png"],
  "datePublished": "2026-11-20T10:00:00+03:00",
  "dateModified": "2026-12-01T09:00:00+03:00",
  "author": [{ "@type": "Person", "name": "Имя Фамилия", "url": "https://example.com/about" }],
  "publisher": { "@id": "https://example.com/#organization" },
  "mainEntityOfPage": "https://example.com/blog/subtitles-reels"
}
</script>
```

- `dateModified` меняй, когда правишь текст, а не при каждой сборке (как `<lastmod>` в карте сайта, D9).
- `author` — живой человек или организация. Выдуманный «эксперт» — это ложные данные.

## 6. Закрытый контент: статьи по подписке

Модель «начало статьи видно всем, остальное — по подписке» без разметки похожа на клоакинг (роботу показывают одно, человеку другое). Google просит пометить закрытую часть:

```html
<article>
  <p>Видимое всем начало статьи…</p>
  <div class="paywall">Текст только для подписчиков…</div>
</article>
<script type="application/ld+json">
{
  "@context": "https://schema.org",
  "@type": "Article",
  "headline": "Заголовок статьи",
  "isAccessibleForFree": false,
  "hasPart": {
    "@type": "WebPageElement",
    "isAccessibleForFree": false,
    "cssSelector": ".paywall"
  }
}
</script>
```

`cssSelector` указывает на класс блока, который закрыт. Если закрытых блоков несколько — `hasPart` списком.

## 7. Если Next.js (App Router)

Типы из пакета `schema-dts` ловят ошибки в названиях полей ещё при сборке. **Символ `<` внутри JSON заменяй на `\u003c` всегда:** без этого текст с `</script>` внутри может сломать страницу. Пункт [NX6](../checklist/NX-nextjs.md).

```tsx
// app/[lang]/page.tsx — фрагмент
import type { WebApplication, WithContext } from 'schema-dts'
import { PLANS } from '@/config/plans' // тот же источник, из которого рисуется страница цен

const app: WithContext<WebApplication> = {
  '@context': 'https://schema.org',
  '@type': 'WebApplication',
  name: 'Example',
  url: 'https://example.com/',
  applicationCategory: 'MultimediaApplication',
  operatingSystem: 'Web',
  offers: PLANS.map((p) => ({
    '@type': 'Offer',
    name: p.name,
    price: String(p.priceUsd),
    priceCurrency: 'USD',
  })),
}

export default function Page() {
  return (
    <>
      <script
        type="application/ld+json"
        dangerouslySetInnerHTML={{ __html: JSON.stringify(app).replace(/</g, '\\u003c') }}
      />
      {/* остальная страница */}
    </>
  )
}
```

## 8. Vite SPA

JSON-LD должен оказаться в HTML, который отдаёт сервер. Если сайт рисуется скриптом без пререндера, AI-боты разметку не увидят. Варианты:
- `Organization` и `WebSite` одинаковы для всего сайта — их можно вписать прямо в `index.html`;
- разметку конкретных страниц добавляй через пререндер (см. [meta.md](meta.md), раздел про Vite).

## 9. Проверка

| Чем | Что ловит | Кто |
|---|---|---|
| Rich Results Test — https://search.google.com/test/rich-results | Годится ли разметка для сниппетов Google | ты или агент через браузер |
| Schema Markup Validator — https://validator.schema.org | Ошибки словаря Schema.org | ты или агент через браузер |
| `schema-dts` в TypeScript | Опечатки в названиях полей при сборке | агент |
| Глазами: цены в JSON-LD и на странице тарифов | Расхождение цен | ты или тест, который напишет агент |

## Источники

- Google, SoftwareApplication (нужен `aggregateRating` или `review`): https://developers.google.com/search/docs/appearance/structured-data/software-app
- Google, Organization: https://developers.google.com/search/docs/appearance/structured-data/organization
- Google, Article: https://developers.google.com/search/docs/appearance/structured-data/article
- Google, закрытый (платный) контент: https://developers.google.com/search/docs/appearance/structured-data/paywalled-content
- Google, хлебные крошки (только десктоп): https://developers.google.com/search/docs/appearance/structured-data/breadcrumb
- Google, галерея поддерживаемых типов: https://developers.google.com/search/docs/appearance/structured-data/search-gallery
- Google, журнал изменений (снятие FAQ с 07.05.2026): https://developers.google.com/search/updates
- Google, снятие HowTo (2023): https://developers.google.com/search/blog/2023/08/howto-faq-changes
- Google, AI optimization guide: https://developers.google.com/search/docs/fundamentals/ai-optimization-guide
- Google, общие правила структурированных данных (не размечать невидимое): https://developers.google.com/search/docs/appearance/structured-data/sd-policies
- schema-dts: https://github.com/google/schema-dts
- Schema.org, Offer: https://schema.org/Offer
