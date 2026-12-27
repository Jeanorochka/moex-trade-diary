from decimal import Decimal
from pathlib import Path
from runpy import run_path
from xml.etree import ElementTree
from zipfile import ZipFile

import pytest

from trade_exporter.services.file_analysis import analyze_local_file


ROOT = Path(__file__).resolve().parents[1]
DOCS = ROOT / "docs"


def test_demo_portfolio_export_matches_published_example(tmp_path):
    generate = run_path(str(DOCS / "generate_demo.py"))
    generate["export_demo"](DOCS / "demo-trades.csv", tmp_path)

    for folder in (DOCS, tmp_path):
        workbook = folder / "demo.xlsx"
        analysis = analyze_local_file(workbook, Decimal("250000"))
        period = analysis.summary["portfolio_period"]
        assert period["status"] == "complete"
        assert period["external_flows"] == []
        assert period["total_profit"] == analysis.summary["net_pnl"] == Decimal("4779")
        assert period["days"] == pytest.approx(17)
        annualized = (254779 / 250000) ** (365 / 17) - 1
        assert period["annualized_return"] == pytest.approx(annualized)
        assert period["xirr"] == pytest.approx(annualized)
        with ZipFile(workbook) as archive:
            assert archive.testzip() is None
            assert "xl/charts/chart1.xml" in archive.namelist()
            sheet = ElementTree.fromstring(archive.read("xl/worksheets/sheet1.xml"))
            values = {cell.get("r"): cell.findtext("{*}v") for cell in sheet.findall(".//{*}c")}
            assert float(values["E40"]) == pytest.approx(period["period_return"])
            assert float(values["E47"]) == pytest.approx(annualized)
            assert float(values["E48"]) == pytest.approx(annualized)
            assert all(float(values[cell]) > 0 for cell in ("E42", "E43", "E44"))


def test_readmes_link_to_the_published_report_and_screenshots():
    for name in ("README.md", "README.en.md", "README.zh-CN.md"):
        readme = (ROOT / name).read_text(encoding="utf-8")
        for file in ("demo.xlsx", "demo.json"):
            assert f"docs/{file}" in readme
            assert (DOCS / file).is_file()
        screenshots = [
            "01-trades.png", "02-portfolio.png", "03-returns.png", "04-chart.png",
        ]
        examples = [block.split("</details>", 1)[0] for block in readme.split("<details>")[1:]]
        gallery, = [block for block in examples if "docs/screenshots/" in block]
        offset = 0
        for file in screenshots:
            link = f"(docs/screenshots/{file})"
            offset = gallery.index(link, offset) + len(link)
            assert (DOCS / "screenshots" / file).is_file()
