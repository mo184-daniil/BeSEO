# Каталоги

> Каталоги — это страницы «альтернатива X», «лучшие сервисы для Y», витрины ботов и приложений. Запуск живёт день, а карточка в каталоге — годами: её находят через поиск и иногда цитируют нейросети. Большого трафика не жди. Это 1–2 часа работы один раз.
> Общий список, для любой страны. Русскоязычные каталоги (Startpack, Spark) — в [runet.md](runet.md), раздел 2.7. Запуски — в [launches.md](launches.md).
> Пометки: **[не проверено]**, **[вторично]** — как в [launches.md](launches.md). На 03.12.2026.

## 1. Сводная таблица

| Каталог | Для какого продукта | Правила | Бесплатно? | Ссылка |
|---|---|---|---|---|
| **SaaSHub** | Англоязычные SaaS | Только англоязычные продукты. Без указанных конкурентов заявка уходит в конец очереди. Вейтлисты и бесплатные поддомены не берут | Да | https://www.saashub.com/services/submit |
| **AlternativeTo** | Продукты, у которых есть известные конкуренты | Бесплатная очередь длинная, сроков нет. Ссылки nofollow (поисковик не передаёт по ним вес). Закрытые беты не берут. Накрученные голоса понижают продукт | Да; быстрая проверка платная | https://alternativeto.net/faq/ |
| **G2, Capterra** | Только B2B | Бет и B2C-продуктов не берут. Capterra принадлежит G2 с 05.02.2026 | Базовая карточка — да **[не проверено]** | https://documentation.g2.com/help/docs/finding-or-listing-a-product-on-g2 |
| **Витрины платформ** (Chrome Web Store, маркетплейсы Slack, Zapier, Notion, Figma, GPT Store и др.) | Расширения, интеграции, шаблоны | У каждой своя проверка | Чаще да | [more-free.md](more-free.md) |
| **Каталоги Telegram-ботов и Mini Apps** | Telegram-боты и мини-приложения | У каждого каталога своя форма | Чаще да | раздел 3 |
| **Списки на GitHub** (awesome-lists) | Инструменты для разработчиков, open source | Pull request по правилам списка | Да | раздел 4 |

**Не подходит:** r/InternetIsBeautiful запрещает freemium, регистрацию, ИИ-функции и бизнес-инструменты **[вторично]**.

## 2. Как заполнять карточку

1. **3–5 конкурентов** в заявке: SaaSHub и AlternativeTo показывают карточку на страницах «alternative to [конкурент]». Без конкурентов на SaaSHub заявка уходит в конец очереди.
2. **Одно и то же описание везде:** название, одна фраза «что делает и для кого», 3 главные функции, цена, скриншоты. Нейросети узнают продукт, когда о нём одинаково пишут в разных местах.
3. **Ссылка с кодом источника** (`?utm_source=saashub` и т. п.) — чтобы видеть, какой каталог что дал.
4. **Очереди длинные:** AlternativeTo и большинство каталогов подавай в первую неделю.
5. **Без накрутки отзывов и голосов** — понижают или удаляют ([platform-rules.md](platform-rules.md)).

## 3. Telegram-боты и мини-приложения

- **Свой канал, к которому привязан бот,** — главная площадка ([content.md](content.md)).
- **Описание и кнопки в самом боте.** Имя, описание и картинка в BotFather — это карточка, которую видят в поиске Telegram. Короткое описание бота (до 120 знаков) — это и превью ссылки на бота в других чатах. Шаблон — [templates.md](templates.md), раздел 10; чек-лист — [TG](../checklist/TG-telegram.md).
- **Кнопка «поделиться» и реферальный код.** Ссылка `t.me/<бот>?start=ref_<id>` — видно, кто кого привёл ([../measure/telegram-bot.md](../measure/telegram-bot.md)).
- **Каталоги Mini Apps.** Официальную витрину Mini App Store Telegram собирает из приложений с Main Mini App и оплатой в Stars. Сторонние каталоги: Telegram Apps Center (заявка через @app_moderation_bot) и FindMini.app — **[не проверено, вторично]**. Перед заявкой проверь, живой ли каталог: дата последнего добавления и есть ли там похожие боты.
- **Рунет:** копия канала в MAX ([runet.md](runet.md), раздел 2.5).

## 4. Списки площадок и каталогов на GitHub

Самый большой — [mmccaff/PlacesToPostYourStartup](https://github.com/mmccaff/PlacesToPostYourStartup) (8 547 звёзд на 02.12.2026); есть ещё [DirectorySurf/awesome-launch-platforms](https://github.com/DirectorySurf/awesome-launch-platforms), [mahseema/awesome-saas-directories](https://github.com/mahseema/awesome-saas-directories), [sherotree/free-backlink-sources](https://github.com/sherotree/free-backlink-sources).

- Многие такие списки ведут сами владельцы каталогов.
- По посту на Indie Hackers, из 2 598 сайтов таких списков бесплатная форма без логина нашлась только у 130 **[не проверено]**.
- Не трать неделю на сотню каталогов — хватит 5–10 из таблицы выше.
- Если продукт — инструмент для разработчиков или open source, предложи его в тематический awesome-список через pull request по правилам списка.

## Источники

- SaaSHub: https://www.saashub.com/services/submit
- AlternativeTo: https://alternativeto.net/faq/
- G2 и Capterra: https://documentation.g2.com/help/docs/finding-or-listing-a-product-on-g2 · https://company.g2.com/news/g2-acquires-capterra-software-advice-getapp
- Indie Hackers, исследование 2 598 сайтов: https://www.indiehackers.com/post/we-checked-2-598-sites-from-startup-backlink-lists-only-130-had-a-free-form-we-could-use-without-a-login-FRRucRqFFvsvbNd2TtvS
