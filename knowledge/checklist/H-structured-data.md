# H. Структурированные данные (JSON-LD)

> Скрытый блок с данными о сайте для машин. Шаблоны — [../templates/json-ld.md](../templates/json-ld.md). **Главное правило: только правда и только то, что видно на странице.** Оглавление — [INDEX.md](INDEX.md).

### H1 · Organization и WebSite на главной · средне · агент
- **Кто:** агент.
- **Как проверить:** Rich Results Test (https://search.google.com/test/rich-results), validator.schema.org.
- **Как исправить:** `Organization` (logo от 112×112, `sameAs` — только реальные профили) и `WebSite` (`name`, `alternateName`) по шаблону.
- **Источник:** Dd6GTxNx1pS п.10, DfCFnGSDZ0J н.3, DfbxFTrjwJV м.5; Google, Organization.

### H2 · SoftwareApplication: цены = тарифам; без отзывов ни звёзд, ни цены · мелочь · агент
- **Кто:** агент.
- **Как проверить:** цены в JSON-LD сверены со страницей тарифов, валюта — как на домене.
- **Как исправить:** по желанию. Расширенный сниппет приложения Google показывает, **только если есть `aggregateRating` или `review`**. У нового продукта без отзывов не будет ни звёзд, ни цены — эффекта в выдаче нет. Цены брать из того же места в коде, что рисует страницу тарифов.
- **Источник:** DfCFnGSDZ0J; Google, SoftwareApplication («You must include one of the following properties»).

### H3 · Рейтинг и отзывы — только настоящие и видимые · важно · агент
- **Кто:** агент; отзывы — ты.
- **Как проверить:** на сайте видны эти отзывы, их число совпадает с `ratingCount`.
- **Как исправить:** нет настоящих отзывов — убрать рейтинг из разметки. Выдуманный рейтинг — ручные санкции Google и обман людей. Как честно собрать первые отзывы — CT8.
- **Источник:** Google, правила структурированных данных.

### H4 · FAQPage — только для видимого блока, сниппета нет · мелочь · агент
- **Кто:** агент.
- **Как проверить:** разметка `FAQPage` есть только там, где на странице виден блок вопросов.
- **Как исправить:** не ставить ради выдачи: сниппета «вопросы-ответы» в Google нет с 07.05.2026. `HowTo` не ставить (снят в 2023).
- **Источник:** DfbxFTrjwJV м.5 (обещание устарело); Google, журнал изменений.

### H5 · BreadcrumbList на вложенных страницах · мелочь · агент
- **Кто:** агент.
- **Как проверить:** Rich Results Test.
- **Как исправить:** по шаблону. Хлебные крошки в выдаче Google показывает **только на десктопе**.
- **Источник:** Google, breadcrumb.

### H6 · Article или BlogPosting у статей · средне · агент
- **Когда пропустить:** статей и блога нет.
- **Кто:** агент.
- **Как проверить:** Rich Results Test на 1–2 статьях.
- **Как исправить:** шаблон [../templates/json-ld.md](../templates/json-ld.md), раздел 5: заголовок, картинка, даты, настоящий автор.
- **Источник:** Google, Article.

### H7 · Закрытый контент размечен как закрытый · важно · агент
- **Когда пропустить:** весь контент открыт.
- **Кто:** агент.
- **Как проверить:** у статей «начало всем, остальное по подписке» в разметке есть `isAccessibleForFree: false` и `hasPart` с `cssSelector` закрытого блока.
- **Как исправить:** шаблон, раздел 6. Без разметки закрытый текст похож на клоакинг (роботу одно, человеку другое).
- **Источник:** Google, paywalled content.

## Источники
- Google, SoftwareApplication: https://developers.google.com/search/docs/appearance/structured-data/software-app
- Google, Organization: https://developers.google.com/search/docs/appearance/structured-data/organization
- Google, Article: https://developers.google.com/search/docs/appearance/structured-data/article
- Google, закрытый контент: https://developers.google.com/search/docs/appearance/structured-data/paywalled-content
- Google, breadcrumb: https://developers.google.com/search/docs/appearance/structured-data/breadcrumb
- Google, правила: https://developers.google.com/search/docs/appearance/structured-data/sd-policies
- Google, журнал изменений: https://developers.google.com/search/updates
