"""Generate the combined sample from BrokerReport's file analysis and embed it verbatim."""
import csv
from decimal import Decimal
from io import StringIO
from pathlib import Path

from trade_exporter.services.analytics import analyze_file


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
    analysis = analyze_file(source, starting_capital=Decimal("250000"))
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


def main():
    sample = render_csv(DOCS / "demo-trades.csv")
    (DOCS / "demo.csv").write_text(sample, encoding="utf-8", newline="\n")
    for name in READMES:
        path = DOCS.parent / name
        before, block = path.read_text(encoding="utf-8").split("```csv\n")
        _, after = ("\n" + block).split("\n```\n", 1)
        path.write_text(f"{before}```csv\n{sample}```\n{after}", encoding="utf-8", newline="\n")


if __name__ == "__main__":
    main()
