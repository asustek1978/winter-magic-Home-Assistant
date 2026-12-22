# Winter Magic — by ASUSTEK78

**v1.0.0** · локальное зимнее оформление Home Assistant.  
**Local winter decoration for Home Assistant.**

Гирлянда вдоль четырёх сторон экрана, плавные эффекты, опциональные снег и еловые ветви. Оформление работает поверх интерфейса без изменений системных файлов и не должно перехватывать клики. Компьютеры, телефоны и планшеты настраиваются отдельно.

## Реальные скриншоты

| ПК | Телефон |
|---|---|
| ![Оформление на ПК](previews/desktop-preview.webp) | ![Оформление на телефоне](previews/mobile-preview.webp) |

Скриншоты работающей интеграции на компьютере и телефоне. Изображения с камер на первом снимке размыты для приватности.

## Установка вручную (ZIP)

1. Создайте резервную копию Home Assistant.
2. Распакуйте архив. Скопируйте папку `custom_components/winter_magic` в HA так, чтобы файл оказался по пути `/config/custom_components/winter_magic/manifest.json`. Не копируйте весь архив внутрь папки `custom_components`; вложенной второй папки быть не должно.
3. Перезапустите **Home Assistant Core** (Настройки → Система → Перезапуск).
4. Настройки → Устройства и службы → Добавить интеграцию → найдите **Winter Magic**.
5. Нажмите «Готово». После добавления **один раз полностью обновите страницу** (Ctrl+F5) на ПК; в приложении полностью закройте и снова откройте HA.
6. Настройки → Устройства и службы → Winter Magic → Настроить. Здесь можно выбрать эффект, яркость, скорость, размер и интервал лампочек; доступны также сущности одноимённого устройства.

**HACS:** HACS → ⋮ → Пользовательские репозитории → `https://github.com/asustek1978/winter-magic-Home-Assistant` → тип «Интеграция» → Добавить → Winter Magic → Скачать → перезапуск Core → добавить интеграцию. Если Winter Magic уже настроена, повторно добавлять её не нужно. После обновления перезапустите Core и полностью перезагрузите страницу.

## Настройки по умолчанию

| Параметр | Значение |
|---|---|
| Общее оформление | Включено |
| Гирлянда | Включена |
| Эффект | Плавная радуга |
| Яркость | 70% |
| Скорость | 35% |
| Размер / шаг | 100% / 100% |
| Еловые ветки | Включены |
| Дополнительный снег | Выключен (не заменяет штатные снежинки HA) |
| ПК и мобильные | Включены |
| Сезонное расписание | С 1 декабря по 15 января включительно, по часовому поясу HA |

Отключите «Сезонное расписание», чтобы эффект работал круглый год. Даты вводятся в формате ММ-ДД. Главный выключатель имеет приоритет над расписанием. При активном системном «Уменьшении движения» гирлянда статична, дополнительный снег скрывается. При скрытии вкладки анимация останавливается; при отключении интеграции overlay удаляется из уже подключённых страниц.

## Сущности

Первоначально предлагаются следующие entity_id (HA может изменить их, например, при конфликте). Фактические ID проверяйте в перечне сущностей.

| Сущность | Значение |
|---|---|
| `switch.winter_magic` | Главный выключатель |
| `switch.winter_magic_garland` | Гирлянда |
| `switch.winter_magic_snow` | Дополнительные снежинки |
| `switch.winter_magic_fir` | Еловые уголки |
| `switch.winter_magic_desktop` | ПК |
| `switch.winter_magic_mobile` | Мобильные |
| `switch.winter_magic_seasonal` | Сезонное расписание |
| `number.winter_magic_brightness` | Яркость |
| `number.winter_magic_speed` | Скорость |
| `number.winter_magic_size` | Размер лампочек |
| `number.winter_magic_spacing` | Расстояние между лампочками |
| `select.winter_magic_effect` | Эффект |
| `binary_sensor.winter_magic_active` | Главный выключатель + разрешённый сезон (не состояние каждого браузера) |

Доступные значения `select.winter_magic_effect`: `rainbow`, `wave`, `twinkle`, `breathing`, `classic`, `warm`, `static`. Отображение названий локализовано.

Все настройки хранятся в config entry, без отдельных файлов и внешних API. Сущности и меню настроек работают с одними параметрами. Для управления через голос можно добавить соответствующие switch в Assist и назначить им псевдонимы, например «Новогодняя гирлянда».

## Удаление и неполадки

- Чтобы выключить всё: переключите главный switch в OFF. Это не отключает штатный снег HA.
- Для удаления: Настройки → Устройства и службы → Winter Magic → Удалить; затем удалите папку `/config/custom_components/winter_magic` (или удалите интеграцию через HACS), перезапустите Core и обновите браузер.
- Если интеграция не найдена: проверьте наличие manifest по указанному выше пути, перезапустите Core и обновите браузер.
- Если рамки нет: проверьте главный switch, сезон, устройства, включение гирлянды, яркость, затем обновите страницу. При необходимости откройте журнал Core и консоль браузера.
- Внешние iframe, экран входа в HA и страницы за пределами frontend HA не оформляются. Мобильное устройство определяется по ширине экрана и типу указателя; режим на отдельных нестандартных устройствах может отличаться.

## Проверка и статус релиза

Код рассчитан на Home Assistant Core 2026.12 и использует штатный `frontend.add_extra_js_url` и аутентифицированную WebSocket-подписку. Не нужен ресурс Lovelace и не требуется конфигурация YAML.

Проверено: компиляция Python, синтаксис JavaScript, 5 модульных тестов параметров и реальный рендер Canvas в offscreen-тесте на размерах 1280×800 и 390×844, наличие всех режимов, остановка, смена настроек, фильтр устройств, reduced motion. Скриншотами подтверждено отображение гирлянды и еловых уголков на реальном Home Assistant на ПК и телефоне. Полный цикл тестирования эффектов и их отключения на живой системе ещё не завершён.

### Developer tests

```sh
python -m unittest discover -s tests -p test_settings.py
node --check custom_components/winter_magic/frontend/winter-magic.js
node tests/test_renderer.cjs  # requires @napi-rs/canvas
python tests/test_frontend.py # requires Playwright and working Chromium
```

## English

Install by copying `custom_components/winter_magic` into your HA configuration directory, restart HA Core, add **Winter Magic** from Devices & Services, then reload the browser once. Configure through the integration's options or the provided entities. The default season is December 1 through January 15 inclusive. HA-native snow is not modified; optional extra snow is off by default. No external servers, trackers, YAML or dashboard resources required. This first version needs confirmation on a live Home Assistant instance.

by ASUSTEK78
