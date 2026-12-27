"""Workbook-only labels. Keep imported records, tickers and JSON independent of the UI language."""

# The first cell distinguishes exported reports from imported trade tables with a generic sheet name.
REPORT_TITLES = {
    "ru": ("Отчёт", "Расширенный брокерский отчет"),
    "en": ("Report", "Extended Brokerage Report"),
    "zh-CN": ("报表", "券商交易明细与分析报告"),
}

# Russian labels are also used by report_metrics() and the original export format.
_LABELS = {
    "Торговый результат рассчитан по неполным данным": (
        "Trading results are based on incomplete data", "交易盈亏基于不完整的数据计算",
    ),
    "сделки": ("Trades", "交易明细"),
    "сделки, до комиссий": ("Trades before fees", "交易明细（扣费前）"),
    "открытые позиции": ("Open positions", "当前持仓"),
    "лучшие 5": ("Top 5 gains", "盈利前五名"),
    "худшие 5": ("Top 5 losses", "亏损前五名"),
    "дата": ("Date", "日期"),
    "тикер": ("Ticker", "证券代码"),
    "вход": ("Entry", "开仓价"),
    "выход": ("Exit", "平仓价"),
    "сейчас": ("Current", "现价"),
    "выход / сейчас": ("Exit / current", "平仓价 / 现价"),
    "финрез, {}": ("P&L, {}", "盈亏（{}）"),
    "показатели портфеля, {}": ("Portfolio metrics, {}", "投资组合指标（{}）"),
    "капитал в начале": ("Starting capital", "期初资金"),
    "капитал в конце": ("Ending capital", "期末资金"),
    "капитал сейчас": ("Current capital", "当前资金"),
    "пополнения": ("Deposits", "入金"),
    "выводы": ("Withdrawals", "出金"),
    "финрез портфеля": ("Portfolio P&L", "投资组合盈亏"),
    "доходность за период": ("Period return", "期间收益率"),
    "комиссии сделок": ("Trading fees", "交易手续费"),
    "максимальная просадка": ("Maximum drawdown", "最大回撤"),
    "максимальная просадка, оценка": ("Maximum drawdown (estimate)", "最大回撤（估算）"),
    "var 95%, 1 день": ("1-day VaR (95%)", "单日 VaR（95%）"),
    "var 99%, 1 день": ("1-day VaR (99%)", "单日 VaR（99%）"),
    "var 95%, 1 день, оценка": ("1-day VaR (95%, estimate)", "单日 VaR（95%，估算）"),
    "var 99%, 1 день, оценка": ("1-day VaR (99%, estimate)", "单日 VaR（99%，估算）"),
    "экстраполяция": ("Annualized returns", "年化收益"),
    "текущая годовая доходность": ("Annualized return", "年化收益率"),
    "годовая доходность xirr": ("Money-weighted return (XIRR)", "资金加权年化收益率（XIRR）"),
    "результат по активам, {}": ("P&L by instrument, {}", "各品种盈亏（{}）"),
    "закрыто": ("Realized", "已实现盈亏"),
    "открыто": ("Unrealized", "未实现盈亏"),
    "итого": ("Total", "合计"),
    "известные комиссии:": ("Known fees", "已知手续费"),
    "комиссий всего:": ("Total fees", "手续费合计"),
    "закрытый + открытый результат": ("Realized and unrealized P&L", "已实现与未实现盈亏合计"),
    "закрытый + открытый результат, до комиссий": (
        "Realized and unrealized P&L before fees", "已实现与未实现盈亏合计（扣费前）",
    ),
}


def report_label(code, source):
    if code == "ru" or not source:
        return source
    return _LABELS[source][0 if code == "en" else 1]
