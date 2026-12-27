"""Export the native demo report and refresh the CSV preview in each README."""
import csv
from datetime import datetime, time, timedelta
from decimal import Decimal
from io import StringIO
from pathlib import Path
from shutil import copyfile
from tempfile import TemporaryDirectory
from types import SimpleNamespace
from unittest.mock import patch
from zoneinfo import ZoneInfo

from trade_exporter.domain.models import Account
from trade_exporter.domain.portfolio import CashBalance, PortfolioSnapshot
from trade_exporter.exporters.report import export_report
from trade_exporter.services import portfolio_service
from trade_exporter.services.analytics import analyze_file
from trade_exporter.services.performance import attach_portfolio_performance
from trade_exporter.services.risk import analyze_result_risk


CAPITAL = Decimal("250000")
DOCS = Path(__file__).resolve().parent
READMES = ("README.md", "README.en.md", "README.zh-CN.md")
FIELDS = (
    "type", "date", "ticker", "entry_price", "exit_price", "gross_pnl",
    "commission", "net_pnl", "trades", "wins", "losses", "win_rate",
)


def format_value(key, value):
    if value is None:
        return ""
    if key == "win_rate":
        return f"{value:.2%}"
    if isinstance(value, Decimal):
        number = format(value, "f")
        return number.rstrip("0").rstrip(".") if "." in number else number
    return value


def render_csv(source):
    analysis = analyze_file(source, starting_capital=CAPITAL)
    out = StringIO()
    writer = csv.writer(out, lineterminator="\n")
    writer.writerow(FIELDS)

    def write(kind, row):
        writer.writerow([kind, *(format_value(key, row.get(key)) for key in FIELDS[1:])])

    for trade in analysis.trades.iter_rows(named=True):
        write("TRADE", trade)
    for asset in analysis.by_ticker.iter_rows(named=True):
        write("SUBTOTAL", asset)
    write("TOTAL", analysis.summary)
    return out.getvalue()


def export_demo(source, destination):
    """Supply only synthetic broker data. Use the same analytics and exporter as the desktop app."""
    analysis = analyze_file(source, starting_capital=CAPITAL)
    days = analysis.trades["date"]
    moscow = ZoneInfo("Europe/Moscow")
    start = datetime.combine(days.min(), time.min, tzinfo=moscow)
    end = datetime.combine(days.max() + timedelta(days=1), time.min, tzinfo=moscow)
    equity = CAPITAL + analysis.summary["net_pnl"]
    account = Account("DEMO", "Demo", "demo")
    snapshot = PortfolioSnapshot(
        account.id, account.broker, end - timedelta(microseconds=1), "RUB", equity,
        cash=(CashBalance("RUB", equity),),
        source="Synthetic demo. All trades closed. No deposits or withdrawals.",
    )

    # No account history, saved snapshots, broker credentials or network calls.
    with TemporaryDirectory() as history, patch.object(portfolio_service, "load_portfolio", return_value=snapshot):
        portfolio = portfolio_service.prepare_portfolio_report(
            SimpleNamespace(name="demo"), account, Path(history),
            starting_capital=CAPITAL, capital_started_at=start, results=analysis.daily,
            result_period_start=start, result_period_end=end, cash_flow_mode="manual",
        )
    analysis.summary["risk"] = analyze_result_risk(analysis.daily, CAPITAL, start, end)
    attach_portfolio_performance(analysis, portfolio)
    with TemporaryDirectory() as work:
        paths = export_report(analysis, work, portfolio_report=portfolio)
        destination.mkdir(parents=True, exist_ok=True)
        for path in paths:
            copyfile(path, destination / ("demo" + path.suffix))


def main():
    export_demo(DOCS / "demo-trades.csv", DOCS)
    sample = render_csv(DOCS / "demo-trades.csv")
    (DOCS / "demo.csv").write_text(sample, encoding="utf-8", newline="\n")
    for name in READMES:
        path = DOCS.parent / name
        before, block = path.read_text(encoding="utf-8").split("```csv\n")
        _, after = ("\n" + block).split("\n```\n", 1)
        path.write_text(f"{before}```csv\n{sample}```\n{after}", encoding="utf-8", newline="\n")


if __name__ == "__main__":
    main()
