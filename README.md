# Расширенный брокерский отчет

**Русский** · [English](README.en.md) · [简体中文](README.zh-CN.md)

Выгружайте сделки из Финама, Т-Банка и БКС или откройте готовый файл без подключения к брокеру. В отчёте вы увидите комиссии, результат по каждому инструменту, открытые позиции и динамику сделок.

В левом верхнем углу любого окна можно выбрать русский, английский или упрощённый китайский. Приложение запомнит выбор и будет создавать отчёты Excel на этом языке.

## Скачать [v6.2.0](https://github.com/Jeanorochka/moex-trade-diary/releases/tag/v6.2.0)

| Система | Установка |
| --- | --- |
| [macOS 15+ · Apple Silicon](https://github.com/Jeanorochka/moex-trade-diary/releases/download/v6.2.0/BrokerReport-6.2.0-macOS-arm64.dmg) | Откройте DMG и перетащите BrokerReport в «Программы». |
| [macOS 14+ · Intel](https://github.com/Jeanorochka/moex-trade-diary/releases/download/v6.2.0/BrokerReport-6.2.0-macOS-x86_64.dmg) | Откройте DMG и перетащите BrokerReport в «Программы». |
| [Windows x64](https://github.com/Jeanorochka/moex-trade-diary/releases/download/v6.2.0/BrokerReport-6.2.0-Windows-x64.zip) | Распакуйте ZIP и откройте `BrokerReport.exe`. |
| [Linux x86_64](https://github.com/Jeanorochka/moex-trade-diary/releases/download/v6.2.0/BrokerReport-6.2.0-Linux-x86_64.tar.gz) | Распакуйте архив и запустите `./BrokerReport`. |

[Контрольные суммы SHA-256](https://github.com/Jeanorochka/moex-trade-diary/releases/download/v6.2.0/SHA256SUMS) · [Все релизы](https://github.com/Jeanorochka/moex-trade-diary/releases) · [Сборка из исходников](docs/BUILD.md)

В меню Mac «Об этом Mac» процессоры Apple M1 и новее обозначают Apple Silicon. Версии для Mac подписаны локально и не прошли нотариализацию Apple. Версия для Windows без подписи издателя.

## Попробовать без токена

### Пример отчёта Excel

**[Скачать отчёт Excel](https://github.com/Jeanorochka/moex-trade-diary/raw/refs/heads/main/docs/demo.xlsx)** · [JSON для повторного анализа](docs/demo.json)

В примере 12 тестовых сделок за 2–18 марта 2026 года. Начальный капитал — 250 000 ₽. Пополнений и выводов не было, все позиции закрыты.

Для повторного анализа в BrokerReport сохраните `demo.xlsx` и `demo.json` в одной папке.

<details>
<summary>Показать отчёт в Excel · 4 скриншота</summary>

![Список сделок и пять самых прибыльных сделок](docs/screenshots/01-trades.png)

![Убыточные сделки, показатели портфеля, просадка и VaR](docs/screenshots/02-portfolio.png)

![Годовая доходность, XIRR, результаты по активам и комиссии](docs/screenshots/03-returns.png)

![График результата по каждому активу](docs/screenshots/04-chart.png)

</details>

## Получить отчёт от брокера

1. Откройте настройки шестерёнкой справа вверху. Добавьте токен брокера. Для БКС нужен refresh-токен с правами чтения.
2. Выберите брокера, нажмите **«Загрузить счета»**, укажите счёт, период и начальный капитал. Проверьте пополнения и выводы.
3. Выберите папку для выгрузки. На Mac при первой установке это `~/BrokerReport/exports`. При обновлении сохраняется прежняя папка отчётов.

В отчёте Excel все сделки и показатели собраны на одном листе с разбиением на страницы A4 при печати. Для повторного анализа оставьте рядом с XLSX одноимённый JSON. В нём есть исходные данные брокера.

<details>
<summary>Окно выгрузки и расчёт доходности</summary>

![Форма выгрузки брокерского отчёта](https://github.com/user-attachments/assets/eb8e3d5f-9e83-405f-8d02-53491325e939)

Доходность портфеля учитывает и пополнения, и выводы. Нереализованный результат уже входит в стоимость открытых позиций. Годовой пересчёт показывает темп за выбранный период и не прогнозирует будущую доходность. При нехватке истории показатели риска помечены как оценки или остаются пустыми.

</details>

## Хранение данных

На Mac токены сохраняются в Связке ключей, на Windows — с помощью DPAPI. На Linux локальный файл доступен владельцу и не шифруется приложением. Чтобы удалить токен, очистите его поле в настройках и сохраните изменения. Не публикуйте токены и отчёты со счетами.

[История версий](CHANGELOG.md)
