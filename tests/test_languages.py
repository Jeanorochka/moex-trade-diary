from decimal import Decimal
from pathlib import Path
import sys
from zipfile import ZipFile

import pytest
from PySide6.QtCore import QSettings, Qt
from PySide6.QtWidgets import QApplication, QLineEdit

from trade_exporter import cli, gui
from trade_exporter.domain.models import Account
from trade_exporter.i18n import language
from trade_exporter.services.file_analysis import analyze_local_file
from trade_exporter.ui.language import languages
from trade_exporter.ui.theme import configure_app
from trade_exporter.ui.windows import ExportWindow, _Task


DEMO = Path(__file__).resolve().parents[1] / "docs" / "demo.xlsx"


@pytest.fixture
def window(tmp_path, monkeypatch):
    app = QApplication.instance() or QApplication([])
    configure_app(app)
    settings = QSettings(str(tmp_path / "prefs.ini"), QSettings.Format.IniFormat)
    settings.setValue("language", "unknown")
    languages().initialize(settings)
    monkeypatch.setattr(gui, "_read_config", lambda root: {})
    monkeypatch.setattr(gui, "configured_tokens", lambda config: {})
    widget = ExportWindow(tmp_path, token_path=tmp_path / "tokens.dat")
    widget.show()
    try:
        yield widget
    finally:
        widget.close()
        app.processEvents()
        languages().initialize(None)


def switch(widget, code):
    picker = widget.language_box
    picker.setCurrentIndex(picker.findData(code))
    QApplication.processEvents()
    assert language() == code


def test_language_at_first_launch_is_saved_separately_from_tokens(window):
    assert window.language_box.currentData() == "ru"
    window.prompt_for_tokens()
    dialog = window.token_dialog
    field = dialog.fields["finam"]
    field.setText("test-only")
    switch(dialog, "en")
    assert dialog.cancel_button.text() == "Skip"
    assert window.windowTitle() == "Extended Brokerage Report"
    switch(dialog, "zh-CN")
    assert dialog.windowTitle() == "券商令牌"
    assert field.text() == "test-only" and field.echoMode() == QLineEdit.EchoMode.Password
    path = languages().settings.fileName()
    settings = QSettings(path, QSettings.Format.IniFormat)
    assert settings.allKeys() == ["language"]
    assert settings.value("language") == "zh-CN"
    dialog.cancel_button.click()
    languages().initialize(None)
    assert window.language_box.currentData() == "ru"
    languages().initialize(settings)
    assert window.windowTitle() == "券商交易明细与分析报告"


def test_live_switch_keeps_inputs_accounts_and_manual_cash_flows(window):
    window.broker_box.setCurrentIndex(window.broker_box.findData("finam"))
    window._receive("accounts", ("finam", [Account("123456", "Тикер", "finam")]))
    window.capital.setText("250000")
    window.cash_flow_mode.setCurrentIndex(1)
    window.flow_date.setDate(window.last.date())
    window.flow_amount.setText("1000")
    window._add_cash_flow()
    window.flow_amount.setText("500")
    day = window.flow_date.date()
    for code, label in [("en", "Deposit"), ("zh-CN", "入金"), ("ru", "Пополнение")]:
        switch(window, code)
        assert window.account_box.currentText() == "Тикер · …123456"
        assert window.capital.text() == "250000"
        assert window.flow_amount.text() == "500"
        assert window.flow_date.date() == day
        assert window.flow_model.index(0, 1).data() == label
    window.flow_table.selectRow(0)
    window._remove_cash_flow()
    assert not window.cash_flows


def test_loaded_analysis_switches_in_place_and_retains_filter(window):
    window.open_analysis()
    view = window.analysis_window
    result = analyze_local_file(DEMO, Decimal("250000"))
    view.show_analysis(result)
    view.tabs.setCurrentIndex(2)
    view.search.setText("SBER")
    switch(view, "en")
    assert window.start_button.text() == "Export and analyze"
    assert view.cards[0].value.text() == "254,779.00"
    assert view.trade_model.index(0, 2).data() == "Closed"
    switch(window, "zh-CN")
    assert view.language_box.currentData() == "zh-CN"
    assert view.tabs.currentIndex() == 2 and view.tabs.tabText(2) == "交易与持仓"
    assert view.trade_model.headerData(1, Qt.Orientation.Horizontal) == "证券代码"
    assert view.trade_model.index(0, 2).data() == "已平仓"
    assert view.cards[3].value.text() == "50.16%"
    assert view.analysis is result and view.search.text() == "SBER"
    assert view.trade_model.rowCount() == 2 and view.trade_model.index(0, 1).data() == "SBER"
    switch(view, "ru")
    assert view.cards[3].value.text() == "50,16%"


def test_worker_keeps_language_chosen_when_export_started(window):
    results = []
    switch(window, "en")
    job = _Task(lambda emit: results.append(language()), (), window)
    switch(window, "zh-CN")
    job.start()
    assert job.wait(5000)
    assert results == ["en"] and language() == "zh-CN"


@pytest.mark.parametrize("code,title", [
    ("en", "Extended Brokerage Report"), ("zh-CN", "券商交易明细与分析报告"),
])
def test_cli_language_for_help_and_offline_exports(tmp_path, code, title, capsys):
    with pytest.raises(SystemExit) as stopped:
        cli.main(["--help", "--language", code])
    assert stopped.value.code == 0 and title in capsys.readouterr().out
    book, _ = cli.main(["--analyze", str(DEMO), "--output-dir", str(tmp_path), "--language", code])
    with ZipFile(book) as archive:
        assert title in archive.read("xl/sharedStrings.xml").decode()
    assert language() == "ru"


def test_console_error_uses_requested_language(monkeypatch, tmp_path):
    missing = tmp_path / "Данные.xlsx"
    monkeypatch.setattr(sys, "argv", ["BrokerReport", "--language", "en", "--analyze", str(missing)])
    with pytest.raises(SystemExit) as stopped:
        cli.main()
    assert "File not found" in str(stopped.value) and str(missing) in str(stopped.value)
    assert language() == "ru"


@pytest.mark.parametrize("code", ["en", "zh-CN"])
def test_amounts_do_not_change_magnitude_when_switching_language(window, code):
    window.capital.setText("250,000")
    switch(window, code)
    assert window.capital.normalized() == "250.000"
    window.capital.setText("250,000")
    assert window.capital.normalized() == "250000"
    window.cash_flow_mode.setCurrentIndex(1)
    window.flow_date.setDate(window.last.date())
    window.flow_amount.setText("1,234,567.89")
    window._add_cash_flow()
    assert window.cash_flows[0]["amount"] == "1234567.89"
    window.open_analysis()
    view = window.analysis_window
    view.capital.setText("254,779.00")
    switch(view, "ru")
    assert view.capital.normalized() == "254779.00"
    assert window.capital.normalized() == "250000"
