# Коды источников: UTM для сайта, start и startapp для бота

> Код источника — метка в ссылке, по которой видно, откуда пришёл человек. Создаётся **в момент публикации**, это шаг этапа продвижения «перед публикацией». Без кода все переходы сливаются в «прямые заходы», и задним числом это не исправить. Пункты чек-листа — ME4, ME5, TG8. На 02.12.2026.

## 1. Одно правило для всех кодов

Код источника — **`<площадка>_<что>_<неделя>`**. Этот формат — во всех файлах BeSEO и в `.beseo/codes.md`.

| Часть | Что писать | Примеры |
|---|---|---|
| площадка | короткое имя, латиница | `vcru`, `habr`, `reddit`, `tgchat`, `ph` (Product Hunt), `productradar`, `saashub`, `reels`, `tt`, `yt`, `x`, `mail` |
| что | формат или конкретное место: название чата, сабреддита, рубрика | `story`, `launch`, `sideproject`, `montazh`, `howto` |
| неделя | `w` и номер недели года | `w49` |

- Только латиница, цифры и `_`, нижний регистр, без пробелов, до 64 символов (лимит `start` у бота).
- **Постоянная ссылка** (профиль, закреп канала, реферальная) — без недели: `tt_bio`, `tg_pin`, `ref_<id>`.
- **Сайт:** три части — в три UTM: `utm_source=<площадка>`, `utm_medium=<что>`, `utm_campaign=<неделя>`. **Бот:** код целиком в `start` или `startapp`.
- Пример: пост в чате «Монтаж» на 49-й неделе — код `tgchat_montazh_w49`; сайт — `?utm_source=tgchat&utm_medium=montazh&utm_campaign=w49`; бот — `?start=tgchat_montazh_w49`.

## 2. Сайт: UTM-метки

```
https://example.com/?utm_source=vcru&utm_medium=story&utm_campaign=w49
https://example.com/?utm_source=productradar&utm_medium=launch&utm_campaign=w50
https://example.com/?utm_source=tgchat&utm_medium=montazh&utm_campaign=w49
```

- `utm_source` — площадка, `utm_medium` — что, `utm_campaign` — неделя (раздел 1).
- Только латиница, нижний регистр, без пробелов.
- Чтобы Яндекс не считал адреса с метками дублями — `Clean-param` в robots.txt или «Настройка GET-параметров» в Вебмастере (D6).
- **Ссылка ведёт в Telegram-бота?** UTM не сработают — нужен `start` (раздел 3).

## 3. Telegram-бот: start и startapp

| Ссылка | Куда приходит код |
|---|---|
| `https://t.me/<бот>?start=<код>` | Бот получает сообщение `/start <код>` |
| `https://t.me/<бот>?startapp=<код>` или `https://t.me/<бот>/<app>?startapp=<код>` | Mini App получает код в `initData.start_param` (и в параметре адреса `tgWebAppStartParam`) |

- Код для `start` — **до 64 символов** из `A-Z a-z 0-9 _ -`. Сложное содержимое Telegram советует кодировать base64url.
- Для `startapp` официального лимита длины нет (документация tma.js называет 512), но на практике держи один код до 64 символов для обеих ссылок.
- Пример кодов (формат — раздел 1): `vcru_story_w49`, `tgchat_vibe_w49`, `site_hero` (кнопка на своём сайте, постоянная), `ref_<id>` (реферальный код пользователя).
- **Первое касание не перезаписывать:** код из первого `/start` сохраняется навсегда, следующие — просто логируются.

## 4. Таблица кодов

Файл `.beseo/codes.md` в проекте пользователя (или таблица в базе бота). Одна строка — одна публикация.

| Код | Площадка | Публикация | Дата | Ссылка | Режим |
|---|---|---|---|---|---|
| `vcru_story_w49` | vc.ru | История основателя | 03.12.2026 | `https://t.me/example_bot?start=vcru_story_w49` | бот |
| `productradar_launch_w50` | Product Radar | Карточка запуска | 08.12.2026 | `https://example.com/?utm_source=productradar&utm_medium=launch&utm_campaign=w50` | веб |

Правило: нет строки в таблице — нет публикации.

## 5. Сохранить и не потерять

| Режим | Как сохранить первое касание |
|---|---|
| Веб | Счётчик сам пишет UTM визита. Для событий на сервере: при первом визите положить метку в cookie первой стороны (с согласием, если оно нужно твоей аудитории — [README.md](README.md), раздел 3) или в профиль при регистрации |
| Бот | При первом `/start` записать в базу `user_id, code, ts`, если такого `user_id` ещё нет |
| Mini App | Прочитать `initData.start_param` при запуске, отправить на сервер вместе с `initData`; сервер проверяет подпись `initData` (hash) и пишет событие |

`user_id` и коды — персональные данные: упомяни их в политике конфиденциальности. Что ещё нужно — по аудитории: Россия — BeRKN (`https://github.com/mo184-daniil/BeRKN`); ЕС и Великобритания — GDPR и UK GDPR, коротко про согласие — [README.md](README.md), раздел 3; другие страны — проверь местные правила.

## Источники

- Telegram, start-ссылки (до 64 символов, base64url): https://core.telegram.org/bots/features
- Telegram, формат ссылок: https://core.telegram.org/api/links
- Telegram, Mini Apps (`start_param`): https://core.telegram.org/bots/webapps
- tma.js, start parameter: https://docs.telegram-mini-apps.com/platform/start-parameter
- Яндекс, Clean-param: https://yandex.ru/support/webmaster/robot-workings/clean-param.html
