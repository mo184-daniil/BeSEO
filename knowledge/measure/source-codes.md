# Коды источников: UTM для сайта, start и startapp для бота

> Код источника — метка в ссылке, по которой видно, откуда пришёл человек. Создаётся **в момент публикации**, это шаг этапа продвижения «перед публикацией». Без кода все переходы сливаются в «прямые заходы», и задним числом это не исправить. Пункты чек-листа — ME4, ME5, TG8. На 02.12.2026.

## 1. Сайт: UTM-метки

```
https://example.com/?utm_source=vcru&utm_medium=article&utm_campaign=launch
https://example.com/?utm_source=productradar&utm_medium=launch&utm_campaign=launch
https://example.com/?utm_source=tg_chat_montazh&utm_medium=post&utm_campaign=w49
```

- `utm_source` — площадка, `utm_medium` — формат, `utm_campaign` — волна.
- Только латиница, нижний регистр, без пробелов.
- Чтобы Яндекс не считал адреса с метками дублями — `Clean-param` в robots.txt или «Настройка GET-параметров» в Вебмастере (D6).
- **Ссылка ведёт в Telegram-бота?** UTM не сработают — нужен `start` (раздел 2).

## 2. Telegram-бот: start и startapp

| Ссылка | Куда приходит код |
|---|---|
| `https://t.me/<бот>?start=<код>` | Бот получает сообщение `/start <код>` |
| `https://t.me/<бот>?startapp=<код>` или `https://t.me/<бот>/<app>?startapp=<код>` | Mini App получает код в `initData.start_param` (и в параметре адреса `tgWebAppStartParam`) |

- Код для `start` — **до 64 символов** из `A-Z a-z 0-9 _ -`. Сложное содержимое Telegram советует кодировать base64url.
- Для `startapp` официального лимита длины нет (документация tma.js называет 512), но на практике держи один код до 64 символов для обеих ссылок.
- Пример кодов: `vcru_story_w49`, `chat_vibe_1203`, `site_hero`, `ref_<id>` (реферальный код пользователя).
- **Первое касание не перезаписывать:** код из первого `/start` сохраняется навсегда, следующие — просто логируются.

## 3. Таблица кодов

Файл `.beseo/codes.md` в проекте пользователя (или таблица в базе бота). Одна строка — одна публикация.

| Код | Площадка | Публикация | Дата | Ссылка | Режим |
|---|---|---|---|---|---|
| `vcru_story_w49` | vc.ru | История основателя | 03.12.2026 | `https://t.me/example_bot?start=vcru_story_w49` | бот |
| `productradar_launch` | Product Radar | Карточка запуска | 08.12.2026 | `https://example.com/?utm_source=productradar&utm_medium=launch&utm_campaign=launch` | веб |

Правило: нет строки в таблице — нет публикации.

## 4. Сохранить и не потерять

| Режим | Как сохранить первое касание |
|---|---|
| Веб | Счётчик сам пишет UTM визита. Для событий на сервере: при первом визите положить метку в cookie первой стороны (с согласием) или в профиль при регистрации |
| Бот | При первом `/start` записать в базу `user_id, code, ts`, если такого `user_id` ещё нет |
| Mini App | Прочитать `initData.start_param` при запуске, отправить на сервер вместе с `initData`; сервер проверяет подпись `initData` (hash) и пишет событие |

`user_id` и коды — персональные данные: упомяни их в политике конфиденциальности (BeRKN, `https://github.com/mo184-daniil/BeRKN`).

## Источники

- Telegram, start-ссылки (до 64 символов, base64url): https://core.telegram.org/bots/features
- Telegram, формат ссылок: https://core.telegram.org/api/links
- Telegram, Mini Apps (`start_param`): https://core.telegram.org/bots/webapps
- tma.js, start parameter: https://docs.telegram-mini-apps.com/platform/start-parameter
- Яндекс, Clean-param: https://yandex.ru/support/webmaster/robot-workings/clean-param.html
