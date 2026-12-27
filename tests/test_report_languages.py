from pathlib import Path
import re
from xml.etree import ElementTree
from zipfile import ZipFile

import orjson
import polars as pl
import pytest

from trade_exporter.exporters.excel import write_workbook
from trade_exporter.exporters.report import export_report
from trade_exporter.i18n import using_language
from trade_exporter.services.analytics import analyze_file, load_report_portfolio


DOCS = Path(__file__).resolve().parents[1] / "docs"


@pytest.mark.parametrize("code,sheet,title,risk_label,chart_title", [
    ("en", "Report", "Extended Brokerage Report", "Maximum drawdown (estimate)", "Realized and unrealized P&L"),
    ("zh-CN", "报表", "券商交易明细与分析报告", "最大回撤（估算）", "已实现与未实现盈亏合计"),
])
def test_localized_report_preserves_print_layout_data_and_chart(
    tmp_path, code, sheet, title, risk_label, chart_title,
):
    with using_language(code):
        analysis = analyze_file(DOCS / "demo.xlsx")
        portfolio = load_report_portfolio(DOCS / "demo.xlsx")
        workbook, sidecar = export_report(analysis, tmp_path, portfolio_report=portfolio)
    with using_language("ru"):
        _, original = export_report(analysis, tmp_path / "ru", portfolio_report=portfolio)
    assert orjson.loads(sidecar.read_bytes()) == orjson.loads(original.read_bytes())
    with ZipFile(workbook) as archive:
        book = ElementTree.fromstring(archive.read("xl/workbook.xml"))
        assert book.find(".//{*}sheet").get("name") == sheet
        names = {node.get("name"): node.text for node in book.findall(".//{*}definedName")}
        assert names["_xlnm.Print_Titles"] == f"'{sheet}'!$1:$2"
        assert names["_xlnm.Print_Area"] == f"'{sheet}'!$A$1:$E$73"

        strings = ElementTree.fromstring(archive.read("xl/sharedStrings.xml"))
        labels = [node.text for node in strings.findall(".//{*}t")]
        assert title in labels and risk_label in labels
        assert not re.search("[А-Яа-яЁё]", "".join(labels))
        assert b"yyyy-mm-dd" in archive.read("xl/styles.xml")
        cells = ElementTree.fromstring(archive.read("xl/worksheets/sheet1.xml"))
        values = {cell.get("r"): cell.findtext("{*}v") for cell in cells.findall(".//{*}c")}
        assert float(values["E47"]) == pytest.approx(analysis.summary["portfolio_period"]["annualized_return"])
        assert float(values["E48"]) == pytest.approx(analysis.summary["portfolio_period"]["xirr"])
        chart = ElementTree.fromstring(archive.read("xl/charts/chart1.xml"))
        assert chart.findtext(".//{*}t") == chart_title
        refs = {item.text.replace("'", "") for item in chart.findall(".//{*}f")}
        assert refs == {f"{sheet}!$B$52:$B$57", f"{sheet}!$E$52:$E$57"}

    with using_language("zh-CN" if code == "en" else "en"):
        assert analyze_file(workbook).summary["net_pnl"] == 4779
        assert load_report_portfolio(workbook).summary["account_id"] == "DEMO"
        sidecar.unlink()
        with pytest.raises(ValueError, match="JSON"):
            analyze_file(workbook)


@pytest.mark.parametrize("sheet", ["Report", "报表"])
def test_plain_trade_sheet_with_common_name_does_not_require_json(tmp_path, sheet):
    workbook = write_workbook(tmp_path / "table.xlsx", {sheet: pl.read_csv(DOCS / "demo-trades.csv")})
    assert analyze_file(workbook).summary["net_pnl"] == 4779
    assert load_report_portfolio(workbook) is None


@pytest.mark.parametrize("code,warning,fees,chart_title", [
    ("en", "Trading results are based on incomplete data", "Known fees", "Realized and unrealized P&L before fees"),
    ("zh-CN", "交易盈亏基于不完整的数据计算", "已知手续费", "已实现与未实现盈亏合计（扣费前）"),
])
def test_localized_incomplete_report(tmp_path, code, warning, fees, chart_title):
    analysis = analyze_file(DOCS / "demo-trades.csv")
    analysis.summary.update(result_complete=False, commission_complete=False)
    with using_language(code):
        workbook, _ = export_report(analysis, tmp_path)
    with ZipFile(workbook) as archive:
        strings = ElementTree.fromstring(archive.read("xl/sharedStrings.xml"))
        labels = [node.text for node in strings.findall(".//{*}t")]
        assert warning in labels and fees in labels
        chart = ElementTree.fromstring(archive.read("xl/charts/chart1.xml"))
        assert chart.findtext(".//{*}t") == chart_title
