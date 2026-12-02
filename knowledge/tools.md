# Чужие инструменты, скиллы и агенты: один общий список

> Здесь всё чужое, что встречается вокруг SEO, продвижения и замера: скиллы для ИИ-агентов, проверялки, библиотеки, связки агентов. Что брать, что держать справочником, что не брать. Звёзды, лицензии и даты — на 02.12.2026, по данным GitHub. Мы ничего из этого не устанавливали и не запускали, только читали файлы.
> Скилл — папка с инструкцией `SKILL.md`, которую ИИ-агент (Claude Code, Codex, Cursor) читает и выполняет. Звёзды не равны качеству: коллекция на 43 тысячи звёзд оказалась слабее скилла на 3 тысячи.
> Обычно ставить ничего не нужно: агенты и скиллы BeSEO уже собраны из лучших частей этих наборов ([../THIRD_PARTY.md](../THIRD_PARTY.md)) и сверены с чек-листом.

## ! Перед установкой любого чужого скилла или агента

Агент или скилл с доступом к терминалу может сделать на твоём компьютере всё, что можешь ты. В феврале 2026 Snyk проверил 3 984 скилла: у 13,4% критичные проблемы, у 36,8% хотя бы одна, 76 оказались вредоносными ([ToxicSkills](https://snyk.io/blog/toxicskills-malicious-ai-agent-skills-clawhub/)).

| Правило | Почему |
|---|---|
| Сначала прочитай `SKILL.md` и все скрипты в папке. Или попроси агента прочитать и пересказать, ничего не запуская | Скилл выполняется с твоими правами: видит код, ключи в `.env`, может слать запросы |
| Не ставь связку на 100+ агентов целиком. Возьми один-два нужных файла и прочитай их | Чем больше чужого текста, тем больше шансов на вредное или устаревшее |
| `curl … \| bash` и `irm … \| iex` вслепую не запускать (так ставится, например, geo-seo-claude) | Это «скачай и сразу выполни». Скачай файл, прочитай, потом решай |
| Ищи в файле: поле `tools` (если его нет, агент получает все инструменты), отправку данных на чужие адреса, просьбы токенов и паролей, установку своего Python или браузера, «игнорируй предыдущие инструкции» | Так выглядят и вредоносные скиллы, и просто тяжёлые |
| Не верь цифрам в README («+156% цитирований», «+40% трафика») | Почти всегда без открытой методики |
| Не ставь агенту шаблон отчёта с готовыми результатами | Агент начнёт придумывать цифры под шаблон |
| Лицензия: MIT, Apache-2.0, BSD — можно брать с указанием автора. CC-BY-SA и LGPL — с условиями. Нет лицензии или «некоммерческая» — нельзя в платный продукт | Юридический риск |
| Чужие скиллы можно прогнать сканером [NVIDIA/SkillSpector](https://github.com/NVIDIA/SkillSpector) | Вторая пара глаз |

Аудит чужим скиллом (claude-seo, `seo-audit`) — по желанию, как второе мнение и только после чтения его кода. Основная проверка в BeSEO — `scripts/check_site.py` и агент `seo-tech-auditor`.

## 1. SEO: брать

| Репозиторий | ★ | Лицензия | Что взять |
|---|---|---|---|
| [coreyhaines31/marketingskills](https://github.com/coreyhaines31/marketingskills) | 63 966 | MIT | Основа. Скиллы `seo-audit` (порядок проверки, отличный раздел про hreflang и canonical), `schema` (уже актуален: пишет о снятии FAQ-сниппетов 07.05.2026), `site-architecture`, `programmatic-seo`, `competitors`. В `ai-seo` устарел блок про llms.txt и FAQ-разметку — его пропускай |
| [addyosmani/web-quality-skills](https://github.com/addyosmani/web-quality-skills) | 3 165 | MIT | Скиллы `seo`, `core-web-vitals`, `performance`. Подход «сначала замер Lighthouse». Поправить: canonical пагинации на 1-ю страницу, `rel=prev/next`, `changefreq` — устарело |
| [vercel/next.js](https://github.com/vercel/next.js) | 143 917 | MIT | Не SEO-пакет, но главное правило: агент читает доки своей версии, а не память. С 16.2 они лежат в `node_modules/next/dist/docs/` (нет `node_modules` — попроси человека `npm i` или бери nextjs.org/docs своей версии); ниже 16.2 — только nextjs.org/docs. Правило — NX1 |
| [GoogleChrome/lighthouse](https://github.com/GoogleChrome/lighthouse) | 31 273 | Apache-2.0 | Проверка SEO, скорости, доступности: `npx lighthouse <адрес>` (ставит пакет — с твоего разрешения) |
| [GoogleChrome/lighthouse-ci](https://github.com/GoogleChrome/lighthouse-ci) | 7 169 | Apache-2.0 | Lighthouse на каждую выкладку — когда появится CI |
| [lycheeverse/lychee](https://github.com/lycheeverse/lychee) | 4 171 | Apache-2.0 | Быстрая проверка битых ссылок. Это отдельная программа: нужна установка (с твоего разрешения) |
| [google/schema-dts](https://github.com/google/schema-dts) | 1 268 | Apache-2.0 | Типы для JSON-LD в TypeScript: агент меньше ошибается в полях |
| [remix-run/react-router](https://github.com/remix-run/react-router) | 56 660 | MIT | Пререндер для Vite-приложений на React Router |
| [preactjs/vite-prerender-plugin](https://github.com/preactjs/vite-prerender-plugin) | 67 | MIT | Пререндер любого Vite-приложения с title и meta на каждый адрес |
| [staylor/react-helmet-async](https://github.com/staylor/react-helmet-async) | 2 302 | Apache-2.0 | Теги `<head>` в SPA. В React 19 обычно не нужен: React сам поднимает `<title>` и `<meta>` в `<head>` |

## 2. SEO: справочник — читать, брать идеи, целиком не ставить

| Репозиторий | ★ | Лицензия | Чем полезен и почему не целиком |
|---|---|---|---|
| [AgriciDaniel/claude-seo](https://github.com/AgriciDaniel/claude-seo) | 34 165 | MIT | 20 агентов и 29 скиллов: аудит живого сайта, хорошие справочники (llms.txt по доказательствам, API Search Console). Тяжёлый: ставит свой Python и Chromium, внутри реклама платного сообщества. Установка — две команды: `/plugin marketplace add AgriciDaniel/claude-seo`, затем `/plugin install claude-seo@agricidaniel-claude-seo`, потом `/seo setup`. Первая команда сама ничего не ставит |
| [AgriciDaniel/claude-blog](https://github.com/AgriciDaniel/claude-blog) | 2 953 | MIT | Пишет и проверяет статьи под поиск. Блог — после консолей, из вопросов людей (CT6) |
| [anthropics/knowledge-work-plugins](https://github.com/anthropics/knowledge-work-plugins) | 37 523 | Apache-2.0 | `small-business/skills/seo-ai-visibility` — честный тон: сайт делаем читаемым, серые приёмы не используем |
| [aaron-he-zhu/aaron-marketing-skills](https://github.com/aaron-he-zhu/aaron-marketing-skills) | 3 226 | Apache-2.0 | `technical-seo-checker` с IndexNow в режиме пробного прогона. 120 скиллов, часть под Китай |
| [msitarzewski/agency-agents](https://github.com/msitarzewski/agency-agents) | 172 727 | MIT | Одно ценное правило: перед правкой title проверь, не отнимет ли страница трафик у соседней (каннибализация). FAQ-разметку считает актуальной — это не так |
| [AminForou/mcp-gsc](https://github.com/AminForou/mcp-gsc) | 2 323 | MIT | Доступ агента к Search Console через MCP. Запись — только при явном флаге `GSC_ALLOW_DESTRUCTIVE=true`. Токен выдаёшь ты |
| [harlan-zw/unlighthouse](https://github.com/harlan-zw/unlighthouse), [JustinBeckwith/linkinator](https://github.com/JustinBeckwith/linkinator) | 4 976 / 1 292 | MIT | Lighthouse по всем страницам сразу; проверка ссылок на Node вместо lychee |
| [samclarke/robots-parser](https://github.com/samclarke/robots-parser) | 170 | MIT | Тест robots.txt на Node |
| [TanStack/router](https://github.com/TanStack/router) | 15 425 | MIT | TanStack Start умеет статический пререндер (опция `prerender`) |
| [ekalinin/sitemap.js](https://github.com/ekalinin/sitemap.js), [jbaubree/vite-plugin-sitemap](https://github.com/jbaubree/vite-plugin-sitemap), [Daydreamer-riri/vite-react-ssg](https://github.com/Daydreamer-riri/vite-react-ssg), [vikejs/vike](https://github.com/vikejs/vike) | — | MIT | Карта сайта и статическая или серверная сборка для стеков без Next.js |
| [AnswerDotAI/llms-txt](https://github.com/AnswerDotAI/llms-txt), [GoogleChrome/web-vitals](https://github.com/GoogleChrome/web-vitals) | 2 709 / 8 714 | Apache-2.0 | Спецификация llms.txt; скорость сайта у реальных посетителей |
| [StJudeWasHere/seonaut](https://github.com/StJudeWasHere/seonaut) | 879 | MIT | Краулер-аудитор: обходит весь сайт, ищет ошибки (один из нескольких похожих) |
| [sethblack/python-seo-analyzer](https://github.com/sethblack/python-seo-analyzer) | 1 496 | BSD-3-Clause-подобная | Краулер на Python. Лицензия пермиссивная (GitHub показывает NOASSERTION из-за изменённой формулировки) — брать можно с указанием автора |
| [ZensInk/awesome-open-source-seo](https://github.com/ZensInk/awesome-open-source-seo) | 42 | CC0-1.0 | Свежий каталог открытых SEO-инструментов |
| [treosh/lighthouse-ci-action](https://github.com/treosh/lighthouse-ci-action), [bojieyang/indexnow-action](https://github.com/bojieyang/indexnow-action) | 1 293 / 65 | MIT | Готовые шаги GitHub Actions. Оба без коммитов полгода и больше (12.03.2026 и 26.05.2026) — проверь перед использованием. Для ручного IndexNow есть `scripts/indexnow.py` |

## 3. SEO: не брать

| Репозиторий | ★ | Почему нет |
|---|---|---|
| [zubair-trabzada/geo-seo-claude](https://github.com/zubair-trabzada/geo-seo-claude) | 12 078 | Цифры без источников, установка через `curl \| bash`, llms.txt подаётся как «стандарт», продажа агентских услуг |
| [wshobson/agents](https://github.com/wshobson/agents) (10 SEO-агентов) | 43 146 | Короткие общие промпты, FAQ- и HowTo-разметка как «быстрый выигрыш», результат не проверяется |
| [VoltAgent/awesome-claude-code-subagents](https://github.com/VoltAgent/awesome-claude-code-subagents) | 26 888 | В шаблонах отчётов — готовые цифры («25% organic traffic increase» в `seo-specialist.md`, «+234%» в `content-marketer.md`). Агент будет их повторять |
| agency-agents → `marketing-aeo-foundations.md` | — | llms.txt назван главным, FAQ-разметка на 100% страниц |
| lst97, rshah515 (заброшен с 08.2025), 0xfurai, davepoon, ruflo, SuperClaude | — | Списки тем без шагов; у части аудитор с правом менять код |
| [contains-studio/agents](https://github.com/contains-studio/agents) | 12 428 | SEO-агента нет, заброшен с 07.2025, без лицензии |
| [Bhanunamikaze/Agentic-SEO-Skill](https://github.com/Bhanunamikaze/Agentic-SEO-Skill) | 1 106 | Производная от claude-seo |
| [alirezarezvani/claude-skills](https://github.com/alirezarezvani/claude-skills) (SEO) | 30 809 | Имена SEO-скиллов совпадают с marketingskills, атрибуции нет. Копия ли это — не доказано, но оригинал надёжнее |
| [yanivgoldenberg/seo-geo-skill](https://github.com/yanivgoldenberg/seo-geo-skill) | 0 | Лицензия PolyForm Noncommercial 1.0.0 — нельзя в коммерческий продукт |
| Мелкие GEO-скиллы (TheSmokeDev/geo-skills, cmj-hub/claude-geo, dalroot/agentic-seo) | ≤ 32 | Ничего нового по сравнению с разделом 1 |
| [stereobooster/react-snap](https://github.com/stereobooster/react-snap) | 5 124 | Заброшен: последний коммит 14.11.2022 |
| [iamvishnusankar/next-sitemap](https://github.com/iamvishnusankar/next-sitemap) | 3 748 | Последний релиз 06.09.2023, последний коммит 10.03.2026. В Next есть встроенный `app/sitemap.ts` |
| [stevenvachon/broken-link-checker](https://github.com/stevenvachon/broken-link-checker) | 2 083 | Почти не развивается. Есть живые замены: lychee, linkinator |
| [iaincollins/structured-data-testing-tool](https://github.com/iaincollins/structured-data-testing-tool) | 82 | Не в архиве, но заброшен: последний коммит 04.05.2022 (ISC) |
| [google/schemarama](https://github.com/google/schemarama) | 151 | В архиве с 13.10.2022 |
| [trailofbits/skills](https://github.com/trailofbits/skills) | — | Хорошие, но CC-BY-SA: пользоваться можно, переносить текст в свой набор без той же лицензии — нельзя |

## 4. Продвижение

| Что | Лицензия | Что делать |
|---|---|---|
| [marketingskills](https://github.com/coreyhaines31/marketingskills) → `skills/launch`, `directory-submissions` | MIT | Справочник. Рунета там нет; советы про FAQ-разметку пропускай. Установка, если всё же нужно: `npx skills add coreyhaines31/marketingskills --skill launch` (ставит пакет — с твоего разрешения) |
| [agency-agents](https://github.com/msitarzewski/agency-agents) → `marketing-reddit-community-builder.md` | MIT | Правило 90/10 уже внутри агента `promo-planner` |
| [mvanhorn/last30days-skill](https://github.com/mvanhorn/last30days-skill) | лицензию не проверяли | Собирает Reddit, X, YouTube, TikTok, HN и др. по теме за 30 дней и пишет бриф — где люди спрашивают про твою тему (рилс Dbc7GQ4pSqi). Прочитай перед установкой |

## 5. Замер и аналитика

Готового скилла «замер Telegram-бота» на рынке нет (поиск на 02.12.2026): скиллы про Mini Apps — о SDK, оплате и деплое. Режим «Telegram-бот» в BeSEO ([measure/telegram-bot.md](measure/telegram-bot.md)) закрывает эту дыру.

| Что | Лицензия, популярность | Чем полезно |
|---|---|---|
| [marketingskills](https://github.com/coreyhaines31/marketingskills) → `analytics`, `conversion-tracking` | MIT | Справочник по UTM, именам событий, GA4. «Цель — на подтверждённый успех». Метрики и Telegram там нет |
| [clamp-sh/analytics-skills](https://github.com/clamp-sh/analytics-skills) → `channel-and-funnel-quality` | MIT, 12★ | Как отличить пустой трафик. Это маркетинг платного Clamp, часть порогов без источников |
| PostHog: официальный MCP и плагин для Claude Code | плагин MIT | Лучший из чужих вариантов для серверных событий бота. 1 млн событий в месяц бесплатно |
| [googleanalytics/google-analytics-mcp](https://github.com/googleanalytics/google-analytics-mcp) | Apache-2.0, ~3,9 тыс.★ | Чтение GA4, есть отчёт по воронке. Только для GA4 |
| [devcrabs-inc/yandex-metrika-mcp](https://github.com/devcrabs-inc/yandex-metrika-mcp) | MIT, 132★ | Чтение Метрики, сторонний, только чтение |
| [telegram-mini-apps-dev/analytics](https://github.com/telegram-mini-apps-dev/analytics) (Telegram Analytics SDK) | MIT | Запуски Mini App и события TON Connect, токен через TON Builders. Бесплатен ли и нужен ли для каталогов — не подтвердилось |
| Combot | платный, есть бесплатный | Статистика групп и каналов: Free — 32 дня истории, Pro $7.99 в месяц |
| Botan | — | Закрыт в 2018 году, советы с ним устарели |
| Telemetree | — | Цены противоречивые, страница не открылась — не проверено |

Для одного автора с ботом хватит своей таблицы событий в базе бота — платные сервисы не нужны.

## 6. Платные связки

Есть: ClaudeKit Marketing и Growth Kit (от $49 до $99 разово, страницы расходятся), наборы на Gumroad от $1, Marketing Suite Bundle на agensi.io. Содержимое не проверялось, мы их не покупали. Всё нужное для запуска есть в бесплатном выше и в BeSEO.

## Источники

- Метаданные репозиториев: GitHub API, 02.12.2026, ссылки в таблицах
- Snyk, ToxicSkills (02.2026): https://snyk.io/blog/toxicskills-malicious-ai-agent-skills-clawhub/
- Claude Code, скиллы: https://code.claude.com/docs/en/skills
- Google, AI optimization guide (почему FAQ-разметка и llms.txt не дают преимущества): https://developers.google.com/search/docs/fundamentals/ai-optimization-guide
- PostHog и Claude Code: https://posthog.com/docs/model-context-protocol/claude-code
- Combot: https://combot.org
- Botan SDK (закрыт): https://github.com/botanio/sdk
- Рилсы DfCFnGSDZ0J, DfbxFTrjwJV (SEO-скиллы), Dbc7GQ4pSqi (last30days) — ссылки в [../SOURCES.md](../SOURCES.md)
