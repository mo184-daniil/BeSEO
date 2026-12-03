@AGENTS.md

## Только для Claude Code

- **Агенты** в [agents/](agents/): `seo-tech-auditor` (аудит, только чтение, модель sonnet), `seo-content` (смысл и GEO), `seo-fixer` (правки после «ок»), `promo-planner` (продвижение и запуск), `measure` (замер: сайт и Telegram-бот). Каждый тонкий: роль, права, модель и «выполняй skills/<этап>/SKILL.md». Главный скилл `beseo` поручает им шаги узкой задачей.
- **Плагин:** корень репозитория = корень плагина, манифест — [.claude-plugin/plugin.json](.claude-plugin/plugin.json), каталог — [.claude-plugin/marketplace.json](.claude-plugin/marketplace.json). Установка: `/plugin marketplace add mo184-daniil/BeSEO`, затем `/plugin install beseo@beseo`. В плагине компоненты получают префикс: скилл `beseo:beseo`, агент `beseo:seo-tech-auditor`.
- В скиллах и агентах путь к корню плагина — `${CLAUDE_PLUGIN_ROOT}`, именно в фигурных скобках: Claude Code подставляет его в текст при загрузке. В окружении Bash этой переменной нет — в команду пишется готовый путь. Не подставилась — скилл ищет файл поиском (Glob) `**/beseo/beseo/*/…` в `~/.claude`. При ручной установке корень — папка на два уровня выше `SKILL.md`.
- Этот файл нужен, когда репозиторий открыт как проект. Как контекст плагина `CLAUDE.md` не загружается — всё нужное есть в скиллах.
