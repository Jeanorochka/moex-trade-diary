import csv
from io import StringIO
from pathlib import Path
from runpy import run_path


ROOT = Path(__file__).resolve().parents[1]


def test_demo_csv_and_readmes_match_the_calculated_report():
    docs = ROOT / "docs"
    sample = (docs / "demo.csv").read_text(encoding="utf-8")
    render_csv = run_path(str(docs / "generate_demo.py"))["render_csv"]
    assert sample == render_csv(docs / "demo-trades.csv")
    reader = csv.DictReader(StringIO(sample))
    rows = list(reader)
    assert all(None not in row and None not in row.values() for row in rows)
    assert [row["type"] for row in rows] == ["TRADE"] * 12 + ["SUBTOTAL"] * 6 + ["TOTAL"]
    total = rows[-1]
    assert (total["gross_pnl"], total["commission"], total["net_pnl"]) == ("5000", "221", "4779")
    assert (total["trades"], total["wins"], total["losses"], total["win_rate"]) == ("12", "8", "4", "66.67%")

    for name in ("README.md", "README.en.md", "README.zh-CN.md"):
        text = (ROOT / name).read_text(encoding="utf-8")
        assert f"```csv\n{sample}```" in text
        assert "(docs/demo.csv)" in text and "(docs/demo-trades.csv)" in text
