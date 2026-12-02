# Чужие части и их лицензии

> Агенты в [agents/](agents/) и скиллы в [skills/](skills/) написаны заново по-русски под порядок BeSEO и наш чек-лист. Из открытых наборов взяты идеи и отдельные правила — только из репозиториев под MIT. Текст из репозиториев под CC-BY-SA, AGPL и без лицензии не копировался, на них только ссылки. В начале каждого файла агента есть комментарий: откуда что взято и что изменено.
> Лицензии сверены 02.12.2026 по файлу LICENSE в корне каждого репозитория. Сам BeSEO — под MIT ([LICENSE](LICENSE)).

## Что откуда взято

| Источник | Файлы | Лицензия, правообладатель | Куда | Что взято |
|---|---|---|---|---|
| [AgriciDaniel/claude-seo](https://github.com/AgriciDaniel/claude-seo) | `agents/seo-schema.md`, `agents/seo-geo.md` | MIT, (c) 2026 agricidaniel | `seo-tech-auditor`, `seo-content`, `seo-fixer` | FAQ-сниппеты Google сняты, `FAQPage` — только для видимого блока, `QAPage` для настоящих вопросов; чужие страницы и ответы нейросетей — недоверенные данные |
| [coreyhaines31/marketingskills](https://github.com/coreyhaines31/marketingskills) | `skills/seo-audit` | MIT, (c) 2025 Corey Haines | `seo-tech-auditor`, `seo-fixer` | Canonical у языковых версий; в Next.js `alternates.languages` текущую локаль добавлять явно |
| то же | `skills/launch`, `skills/directory-submissions` | то же | `promo-planner`, `beseo-promo` | Проверка готовности «просто, любимо, законченно» (SLC); что не делать с каталогами и Product Hunt |
| то же | `skills/analytics`, `skills/conversion-tracking` | то же | `measure`, `beseo-measure`, `beseo-weekly` | Считать скриптом; одно окно для числителя и знаменателя; незакрытая когорта ждёт; цель на подтверждённый успех; «тег сработал» ≠ «цель дошла»; пометка, откуда известно |
| [msitarzewski/agency-agents](https://github.com/msitarzewski/agency-agents) | `marketing/marketing-seo-specialist.md` | MIT, (c) 2025 AgentLand Contributors | `seo-content`, `beseo-fix` | Проверка каннибализации перед правкой title и h1 |
| то же | `marketing/marketing-reddit-community-builder.md` | то же | `promo-planner`, `beseo-promo` | Правило 90/10 |
| [affaan-m/ECC](https://github.com/affaan-m/ECC) | `agents/seo-specialist.md` | MIT, (c) 2026 Affaan Mustafa | `seo-tech-auditor`, `seo-fixer` | Формат находки «серьёзность / где / что / как исправить»; «без SEO-фольклора» |
| [clamp-sh/analytics-skills](https://github.com/clamp-sh/analytics-skills) | `skills/channel-and-funnel-quality` | MIT, (c) 2026 Clamp contributors | `measure`, `beseo-weekly` | Качество канала по всей воронке; признаки пустого трафика |
| [wshobson/agents](https://github.com/wshobson/agents) | `plugins/security-scanning/commands/security-hardening.md` | MIT, (c) 2024 Seth Hobson | главный скилл `beseo` | Файл состояния вместо памяти; остановки перед правками; стоп при ошибке |

## Только ссылки, без заимствования текста

| Источник | Лицензия | Где упомянут |
|---|---|---|
| [trailofbits/skills](https://github.com/trailofbits/skills) | CC-BY-SA-4.0 | [knowledge/tools.md](knowledge/tools.md): только ссылка |
| [contains-studio/agents](https://github.com/contains-studio/agents) | нет лицензии | [knowledge/tools.md](knowledge/tools.md): только ссылка |
| Рилсы из [SOURCES.md](SOURCES.md) | нет лицензии | Идеи пересказаны своими словами, расшифровки не копировались |

## Текст лицензии MIT

Одинаков для всех источников из первой таблицы, отличается только строка правообладателя:

```
Copyright (c) 2026 agricidaniel
Copyright (c) 2025 Corey Haines
Copyright (c) 2025 AgentLand Contributors
Copyright (c) 2026 Affaan Mustafa
Copyright (c) 2026 Clamp contributors
Copyright (c) 2024 Seth Hobson
```

```
MIT License

Copyright (c) <год> <правообладатель — см. список выше>

Permission is hereby granted, free of charge, to any person obtaining a copy
of this software and associated documentation files (the "Software"), to deal
in the Software without restriction, including without limitation the rights
to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
copies of the Software, and to permit persons to whom the Software is
furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in all
copies or substantial portions of the Software.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE
SOFTWARE.
```
