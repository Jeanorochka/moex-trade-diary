from datetime import date

import pytest

from trade_exporter.gui import build_export_args
from trade_exporter.message_strings import translate_message


@pytest.mark.parametrize("code", ["en", "zh-CN"])
def test_worker_messages_preserve_data(code):
    path = "Счета: Выгрузка завершена {январь}.XLSX"
    reason = "Для анализа чистого отчёта нужен JSON рядом с Excel: {январь}.json"
    localized = translate_message(f"Не удалось прочитать {path}: {reason}", code)
    assert path in localized
    assert "{январь}.json" in localized
    assert "Не удалось" not in localized
    assert "Для анализа" not in localized

    error = "Строка 17, gross_pnl: некорректное число 'a' (до 20 целых и 18 дробных разрядов)"
    localized = translate_message(error, code)
    assert "некорректное" not in localized
    assert all(value in localized for value in ("17", "gross_pnl", "'a'", "20", "18"))


@pytest.mark.parametrize("code", ["en", "zh-CN"])
def test_broker_messages_preserve_masks_and_unknown_errors(code):
    masked = "Не найден токен Finam. Укажи *** в окружении или .env."
    localized = translate_message(masked, code)
    assert localized != masked
    assert all(value in localized for value in ("Finam", "***", ".env"))
    for source in (
        'Finam API 403: {"message": "Выберите брокера."}',
        "Личный счёт (БКС)",
        "Книга.xlsx",
        "reports/Счета загружены: 5.",
        "",
    ):
        assert translate_message(source, code) == source


def test_progress_and_errors():
    assert translate_message("Счета загружены: 3.", "en") == "Accounts loaded: 3."
    assert translate_message("Счета загружены: 3.", "zh-CN") == "已加载 3 个账户。"
    error = "БКС API: HTTP 401. Проверьте refresh-токен для чтения."
    assert translate_message(error, "en") == "BCS API: HTTP 401. Check your read-only refresh token."
    assert translate_message(error, "zh-CN") == "BCS API：HTTP 401。请检查只读刷新令牌。"
    assert translate_message(error, "ru") == translate_message(error, "other") == error


def test_numbered_cash_flow_error():
    with pytest.raises(ValueError) as exc:
        build_export_args(
            "finam", "demo", "01.03.26", "02.03.26", "1000", today=date(2026, 3, 31),
            cash_flow_mode="manual", cash_flows=[{"date": "19.03.26", "kind": "deposit", "amount": "5"}],
        )
    source = str(exc.value)
    assert translate_message(source, "en") == "Transaction 1: The deposit or withdrawal must fall within the selected period."
    assert translate_message(source, "zh-CN") == "第 1 笔交易：出入金日期必须在所选期间内。"
