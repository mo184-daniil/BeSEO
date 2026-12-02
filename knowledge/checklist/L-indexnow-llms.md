# L. IndexNow и llms.txt

> Оба пункта — по желанию и в самом конце. Видимость в AI-поиске даёт обычная база (B1, D3, K5), а не особые файлы ([../seo/geo-and-intents.md](../seo/geo-and-intents.md)). Оглавление — [INDEX.md](INDEX.md).

### L1 · Файл ключа IndexNow на каждом домене · мелочь · скрипт
- **Когда упростить:** сайт из 1–3 страниц — по желанию.
- **Кто:** агент.
- **Как проверить:** `python scripts/check_site.py example.com --indexnow-key KEY` — строка `[L1]`.
- **Как исправить:** файл `/<ключ>.txt` с ключом внутри в корне сайта ([../seo/consoles.md](../seo/consoles.md), раздел 4). IndexNow — для Bing, Яндекса и других; Google не участвует.
- **Источник:** DfbxFTrjwJV; IndexNow, документация.

### L2 · IndexNow после выкладки · мелочь · агент
- **Кто:** агент.
- **Как проверить:** `python scripts/indexnow.py example.com --key KEY` — сначала без `--send` (только список), потом с `--send`: ответ 200 или 202.
- **Как исправить:** встроить отправку в выкладку, где менялись страницы. Не чаще раза в 10 минут на адрес — рекомендация Яндекса.
- **Источник:** DfbxFTrjwJV; IndexNow, документация.

### L3 · llms.txt — по желанию, последним · мелочь · скрипт
- **Когда пропустить:** Telegram-бот без публичного API и документации для разработчиков.
- **Кто:** агент.
- **Как проверить:** `check_site.py` — строка `[L3]` (отсутствие файла — не ошибка).
- **Как исправить:** шаблон [../templates/llms.txt](../templates/llms.txt), 10 минут. Google его не использует вовсе, Яндекс тоже не поддерживает; польза — для ассистентов кода, если есть API или документация.
- **Источник:** DfCFnGSDZ0J н.2, DfbxFTrjwJV м.2; Google, AI optimization guide; Яндекс, Алиса AI.

## Источники
- IndexNow, документация: https://www.indexnow.org/documentation
- Google, AI optimization guide: https://developers.google.com/search/docs/fundamentals/ai-optimization-guide
- Яндекс, Алиса AI и сайты: https://yandex.ru/support/webmaster/ru/alice
