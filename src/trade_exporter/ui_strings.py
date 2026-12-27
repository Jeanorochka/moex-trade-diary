"""Desktop text keyed by its original Russian label, with English and Simplified Chinese."""

STRINGS = {
    # Application and window controls
    "Расширенный брокерский отчет": ("Extended Brokerage Report", "券商交易明细与分析报告"),
    "Расширенный\nброкерский отчет": ("Extended\nBrokerage Report", "券商交易明细\n与分析报告"),
    "Язык": ("Language", "语言"),
    "Свернуть": ("Minimize", "最小化"),
    "Закрыть": ("Close", "关闭"),
    "Развернуть": ("Maximize", "最大化"),
    "Восстановить": ("Restore", "还原"),
    "Не удалось завершить операцию.": ("The operation failed.", "操作失败。"),
    "Дождитесь завершения операции, затем закройте окно.": (
        "Wait for the operation to finish before closing this window.",
        "请在操作完成后关闭窗口。",
    ),
    "Дождитесь завершения анализа файла.": ("Wait for the file analysis to finish.", "请等待文件分析完成。"),

    # Broker credentials
    "Финам": ("Finam", "Finam"),
    "Т-Банк": ("T-Bank", "T-Bank"),
    "БКС": ("BCS", "BCS"),
    "Токены брокеров": ("Broker tokens", "券商令牌"),
    "Настройки токенов": ("Token settings", "令牌设置"),
    "Вставьте API-токен своего брокера. Для анализа готового файла токен не нужен.": (
        "Paste your broker’s API token. You can analyze a local file without a token.",
        "请粘贴券商的 API 令牌。分析本地文件无需令牌。",
    ),
    "Вставьте API токен": ("Paste API token", "粘贴 API 令牌"),
    "Отмена": ("Cancel", "取消"),
    "Сохранить": ("Save", "保存"),
    "Пропустить": ("Skip", "跳过"),
    "Не удалось прочитать сохранённые токены. Их можно ввести заново.": (
        "Couldn’t read the saved tokens. You can enter them again.",
        "无法读取已保存的令牌，请重新输入。",
    ),
    "Не удалось сохранить токены для этого пользователя.": (
        "Couldn’t save tokens for the current user.",
        "无法为当前用户保存令牌。",
    ),

    # Export form
    "Выгрузка": ("Export", "导出"),
    "Аналитика файла": ("File analysis", "文件分析"),
    "Выгрузка и аналитика": ("Export and analysis", "导出与分析"),
    "Выберите счёт и период": ("Select an account and date range", "选择账户和日期范围"),
    "Параметры отчёта": ("Report settings", "报表设置"),
    "Выберите брокера": ("Select a broker", "选择券商"),
    "Выберите брокера.": ("Select a broker.", "请选择券商。"),
    "Загрузить счета": ("Load accounts", "加载账户"),
    "Сначала загрузите счета": ("Load accounts first", "请先加载账户"),
    "Брокер": ("Broker", "券商"),
    "Счёт": ("Account", "账户"),
    "Например, 130 000": ("e.g. 130000", "例如 130000"),
    "Дата начала": ("Start date", "开始日期"),
    "Дата окончания": ("End date", "结束日期"),
    "Капитал на дату начала": ("Starting capital", "期初资金"),
    "Обзор…": ("Browse…", "浏览…"),
    "Папка результатов": ("Output folder", "导出文件夹"),
    "Пополнения и выводы": ("Deposits and withdrawals", "出入金"),
    "Из данных брокера": ("Use broker data", "使用券商数据"),
    "Ввести вручную": ("Enter manually", "手动输入"),
    "Пополнение": ("Deposit", "入金"),
    "Вывод": ("Withdrawal", "出金"),
    "Дата": ("Date", "日期"),
    "Операция": ("Type", "类型"),
    "Сумма": ("Amount", "金额"),
    "Добавить": ("Add", "添加"),
    "Удалить выбранное": ("Remove selected", "删除所选项"),
    "Укажите все внешние движения за период. Ручной список заменяет данные брокера, пустой список означает отсутствие операций.": (
        "Enter all deposits and withdrawals for the period. Your entries replace the broker’s data. "
        "Leave the list empty if there were none.",
        "请填写本期全部出入金记录。手动记录会替代券商数据。若本期没有出入金，请留空。",
    ),
    "Выгрузить и рассчитать": ("Export and analyze", "导出并分析"),
    "Выберите брокера и загрузите счета.": ("Select a broker and load accounts.", "请选择券商并加载账户。"),
    "Открыть Excel": ("Open in Excel", "用 Excel 打开"),
    "Посмотреть аналитику": ("View analysis", "查看分析"),
    "Данные о движениях недоступны": ("Cash flow data unavailable", "暂无出入金数据"),
    "Добавьте токен брокера в настройках и загрузите счета.": (
        "Add your broker token in settings, then load accounts.",
        "请在设置中添加券商令牌，然后加载账户。",
    ),
    "Готово. Отчёт сохранён в выбранной папке.": (
        "Report saved to the selected folder.",
        "报表已保存到所选文件夹。",
    ),

    # File analysis
    "Аналитика файла · ": ("File analysis · ", "文件分析 · "),
    "Аналитика файла · Расширенный брокерский отчет": (
        "File analysis · Extended Brokerage Report", "文件分析 · 券商交易明细与分析报告",
    ),
    "АНАЛИТИКА ФАЙЛА": ("FILE ANALYSIS", "文件分析"),
    "Портфель в цифрах": ("Portfolio overview", "投资组合概览"),
    "Путь к Excel, CSV или TSV": ("Path to an Excel, CSV or TSV file", "Excel、CSV 或 TSV 文件路径"),
    "Выбрать файл…": ("Choose file…", "选择文件…"),
    "Из отчёта, если указан": ("From report if available", "留空则使用报表中的金额"),
    "Рассчитать аналитику": ("Analyze", "开始分析"),
    "Начальный капитал, необязательно": ("Starting capital (optional)", "期初资金（可选）"),
    "Выберите файл. Подключение к брокеру не требуется.": (
        "Choose a file. No broker connection is required.",
        "请选择文件，无需连接券商。",
    ),
    "◎\n\nЗдесь появятся показатели, графики и сделки\nВыберите файл отчёта выше": (
        "◎\n\nYour metrics, charts and trades will appear here.\nChoose a report above.",
        "◎\n\n此处将显示各项指标、图表和交易明细。\n请在上方选择报表文件。",
    ),
    "По активам": ("By asset", "按资产"),
    "Накопленный результат сделок, без переоценки открытых позиций": (
        "Cumulative trading P&L, excluding changes in the value of open positions",
        "累计交易盈亏，不含持仓市值变动",
    ),
    "Динамика сделок": ("Profit and loss", "盈亏走势"),
    "Найти тикер или сделку…": ("Search tickers or trades…", "搜索证券代码或交易…"),
    "Тикер": ("Ticker", "证券代码"),
    "Статус": ("Status", "状态"),
    "Вход": ("Entry", "开仓价"),
    "Выход / Сейчас": ("Exit / Current", "平仓价 / 现价"),
    "Финрез": ("P&L", "盈亏"),
    "Сделки и позиции": ("Trades and positions", "交易与持仓"),
    "Лучшие 5": ("Top 5 gains", "盈利前五名"),
    "Худшие 5": ("Top 5 losses", "亏损前五名"),
    "Лидеры": ("Rankings", "盈亏排行"),
    "Показатель": ("Metric", "指标"),
    "Значение": ("Value", "数值"),
    "Единица": ("Unit", "单位"),
    "Показатели": ("Metrics", "指标"),
    "Выберите отчёт": ("Choose a report", "选择报表"),
    "Отчёты (*.xlsx *.csv *.tsv)": ("Reports (*.xlsx *.csv *.tsv)", "报表 (*.xlsx *.csv *.tsv)"),
    "Выберите файл отчёта для анализа.": ("Choose a report to analyze.", "请选择要分析的报表。"),
    "Укажите положительный начальный капитал или оставьте поле пустым.": (
        "Enter starting capital greater than zero or leave the field blank.",
        "请输入大于零的期初资金，或留空。",
    ),
    "Выберите существующий файл для анализа.": ("Choose an existing file to analyze.", "请选择已有文件进行分析。"),
    "Рассчитываем аналитику…": ("Analyzing…", "正在分析…"),
    "Выберите другой файл или проверьте данные отчёта.": (
        "Choose another file or check the report data.",
        "请选择其他文件或检查报表数据。",
    ),
    "{filename} · {count} строк сделок и позиций · {currency}": (
        "{filename} · Trades and positions: {count} · {currency}",
        "{filename} · 交易与持仓共 {count} 条 · {currency}",
    ),
    "Коэффициент": ("Ratio", "比率"),
    "Открыта": ("Open", "持仓中"),
    "Закрыта": ("Closed", "已平仓"),
    "Денежный результат": ("Cash P&L", "现金盈亏"),

    # Charts and tooltips
    "Значение недоступно": ("Value unavailable", "暂无数据"),
    "Нет результатов по активам": ("No results by asset", "暂无资产盈亏数据"),
    "Нет оценки": ("No valuation", "暂无估值"),
    "Закрыто": ("Realized", "已实现盈亏"),
    "Открыто": ("Unrealized", "未实现盈亏"),
    "Итого": ("Total", "合计"),
    "{ticker}\nЗакрыто: {realized} {currency}\nОткрыто: {opened} {currency}\nИтого: {total} {currency}": (
        "{ticker}\nRealized: {realized} {currency}\nUnrealized: {opened} {currency}\nTotal: {total} {currency}",
        "{ticker}\n已实现盈亏：{realized} {currency}\n未实现盈亏：{opened} {currency}\n合计：{total} {currency}",
    ),
    "В файле нет истории сделок": ("No trade history in this file", "文件中没有交易记录"),
    "{date}\nРезультат сделок: {value}": ("{date}\nTrading P&L: {value}", "{date}\n交易盈亏：{value}"),

    # Summary cards and trading metrics
    "Доходность": ("Return", "收益率"),
    "Стоимость портфеля": ("Portfolio value", "投资组合价值"),
    "Результат за период": ("Period P&L", "期间盈亏"),
    "Доходность за период": ("Period return", "期间收益率"),
    "Текущая годовая": ("Annualized return", "年化收益率"),
    "Результат сделок": ("Trading P&L", "交易盈亏"),
    "Комиссии": ("Fees", "手续费"),
    "Прибыльных строк": ("Win rate", "胜率"),
    "Доходность сделок": ("Trading return", "交易收益率"),
    "Результат сделок после известных комиссий": ("Trading P&L after known fees", "扣除已知手续费后的交易盈亏"),
    "Прибыльных строк сделок": ("Share of profitable trades", "盈利交易占比"),
    "Профит-фактор сделок": ("Profit factor", "盈利因子"),
    "Нереализованный результат": ("Unrealized P&L", "未实现盈亏"),

    # Portfolio metrics
    "капитал в начале": ("Starting capital", "期初资金"),
    "капитал в конце": ("Ending capital", "期末资金"),
    "капитал сейчас": ("Current capital", "当前资金"),
    "пополнения": ("Deposits", "入金"),
    "выводы": ("Withdrawals", "出金"),
    "финрез портфеля": ("Portfolio P&L", "投资组合盈亏"),
    "доходность за период": ("Period return", "期间收益率"),
    "комиссии сделок": ("Trading fees", "交易手续费"),
    "максимальная просадка": ("Maximum drawdown", "最大回撤"),
    "var 95%, 1 день": ("1-day VaR at 95%", "单日 VaR（95%）"),
    "var 99%, 1 день": ("1-day VaR at 99%", "单日 VaR（99%）"),
    ", оценка": (" (estimate)", "（估算）"),
    "текущая годовая доходность": ("Annualized return", "年化收益率"),
    "годовая доходность xirr": ("Money-weighted annual return (XIRR)", "资金加权年化收益率（XIRR）"),

    # Data quality notices
    "Полная доходность портфеля недоступна для выбранного периода.": (
        "The full portfolio return is unavailable for this period.",
        "无法计算所选期间的完整投资组合收益率。",
    ),
    "В файле нет полной оценки портфеля, показаны результаты сделок.": (
        "The file lacks a full portfolio valuation. Only trading results are shown.",
        "文件缺少完整的投资组合估值，仅显示交易盈亏。",
    ),
    "Учтены только известные комиссии.": ("Only known fees are included.", "仅计入已知手续费。"),
    "Часть инструментов не входит в расчёт сделок.": (
        "Trading results exclude some instruments.",
        "部分品种未计入交易盈亏。",
    ),
    "Результат по активам показан до комиссий, общая сумма расходов указана отдельно.": (
        "Results by asset are before fees. Total costs are shown separately.",
        "各资产盈亏均未扣除手续费，总费用单独列示。",
    ),
}

# The same metrics appear as lowercase labels in reports and title-initial labels in the UI.
for _label in ("максимальная просадка", "var 95%, 1 день", "var 99%, 1 день"):
    STRINGS[_label + ", оценка"] = tuple(
        label + suffix for label, suffix in zip(STRINGS[_label], STRINGS[", оценка"])
    )

for _label, _translations in tuple(STRINGS.items()):
    if _label[0].islower():
        STRINGS.setdefault(_label[:1].upper() + _label[1:], _translations)
