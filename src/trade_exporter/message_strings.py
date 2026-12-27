"""Translate application-generated messages without translating broker payloads or user input."""

import re


# English, Simplified Chinese. Russian is the application's source language.
_MESSAGES = {
    # Background jobs, status line and output.
    "Загружаю счета: Финам…": ("Loading Finam accounts…", "正在加载 Finam 账户…"),
    "Загружаю счета: Т-Банк…": ("Loading T-Bank accounts…", "正在加载 T-Bank 账户…"),
    "Загружаю счета: БКС…": ("Loading BCS accounts…", "正在加载 BCS 账户…"),
    "Начинаю выгрузку и расчёт аналитики…": ("Starting export and analysis…", "正在开始导出和分析…"),
    "Анализ готового файла": ("Analyzing the file…", "正在分析文件…"),
    "Читаем файл и рассчитываем аналитику…": ("Reading and analyzing the file…", "正在读取并分析文件…"),
    "Получение списка счетов": ("Loading accounts…", "正在加载账户列表…"),
    "Получение текущей стоимости и открытых позиций": (
        "Loading portfolio value and open positions…", "正在获取投资组合价值和当前持仓…",
    ),
    "Получение денежных операций": ("Loading cash transactions…", "正在获取资金流水…"),
    "Расчёт от введённого стартового капитала": (
        "Calculating returns from the starting capital…", "正在根据期初资金计算收益率…",
    ),
    "Получение исторической стоимости портфеля на конец периода": (
        "Loading the closing portfolio value…", "正在获取期末投资组合价值…",
    ),
    "Загрузка исполнений и брокерских отчётов Финама": (
        "Loading fills and brokerage reports from Finam…", "正在从 Finam 获取成交记录和券商报表…",
    ),
    "Сохранение Excel с аналитикой и лидерами сделок": (
        "Saving analysis and trade rankings to Excel…", "正在将分析结果和交易排名保存到 Excel…",
    ),
    "Сохранение Excel с портфелем и финансовыми показателями": (
        "Saving the portfolio and financial metrics to Excel…", "正在将投资组合和财务指标保存到 Excel…",
    ),
    "Выгрузка завершена": ("Export complete.", "导出完成。"),
    "Торговую детализацию выгрузить не удалось. Сохраняю подготовленную оценку портфеля.": (
        "Could not export trade details. Saving the portfolio valuation.", "无法导出交易明细。正在保存投资组合估值。",
    ),
    "Торговую детализацию выгрузить не удалось. Сохраняю отдельно подготовленную оценку портфеля.": (
        "Could not export trade details. Saving the portfolio valuation separately.",
        "无法导出交易明细。正在单独保存投资组合估值。",
    ),

    # Accounts, dates, capital and cash flows.
    "Выберите брокера.": ("Select a broker.", "请选择券商。"),
    "Сначала загрузите и выберите счёт.": ("Load and select an account first.", "请先加载并选择账户。"),
    "У выбранного брокера нет доступных счетов.": (
        "No accounts are available with this broker.", "该券商下没有可用账户。",
    ),
    "Укажите дату в формате дд.мм.гг или дд.мм.гггг.": (
        "Enter the date as DD.MM.YY or DD.MM.YYYY.", "请按 DD.MM.YY 或 DD.MM.YYYY 格式输入日期。",
    ),
    "Дата начала должна быть не позже даты окончания.": (
        "The start date must be on or before the end date.", "开始日期不能晚于结束日期。",
    ),
    "Даты периода не могут быть позже сегодняшнего дня.": ("Dates cannot be in the future.", "所选日期不能晚于今天。"),
    "Укажите положительный начальный капитал: до 20 целых и 18 дробных цифр.": (
        "Enter positive starting capital with up to 20 digits before and 18 after the decimal point.",
        "期初资金必须大于零，整数部分最多 20 位，小数部分最多 18 位。",
    ),
    "Укажите положительный начальный капитал или оставьте поле пустым.": (
        "Enter starting capital greater than zero or leave the field blank.", "请输入大于零的期初资金，或留空。",
    ),
    "Выберите автоматический или ручной ввод пополнений и выводов.": (
        "Choose automatic or manual entry for deposits and withdrawals.", "请选择自动获取或手动录入出入金记录。",
    ),
    "Укажите список пополнений и выводов.": ("Provide the list of deposits and withdrawals.", "请提供出入金记录。"),
    "Для операции нужны дата, направление и сумма.": (
        "Enter the date, transaction type and amount.", "请输入交易日期、出入金类型和金额。",
    ),
    "Дата пополнения или вывода должна входить в выбранный период.": (
        "The deposit or withdrawal must fall within the selected period.", "出入金日期必须在所选期间内。",
    ),
    "Выберите направление операции: пополнение или вывод.": ("Select deposit or withdrawal.", "请选择入金或出金。"),
    "Укажите положительную сумму операции: до 20 целых и 18 дробных цифр.": (
        "Enter a positive amount with up to 20 digits before and 18 after the decimal point.",
        "交易金额必须大于零，整数部分最多 20 位，小数部分最多 18 位。",
    ),
    "Укажите корректную папку результатов.": ("Choose a valid output folder.", "请选择有效的输出文件夹。"),
    "Путь результатов должен указывать на папку.": ("The output path must be a folder.", "输出路径必须指向文件夹。"),
    "Ручные движения должны быть списком строк дата:сумма": (
        "Provide manual cash flows as a list of date:amount entries.", "请按“日期:金额”的格式提供手动出入金记录列表。",
    ),
    "Используй формат дд.мм.гггг:+1000.00 или дд.мм.гггг:-1000.00": (
        "Use DD.MM.YYYY:+1000.00 or DD.MM.YYYY:-1000.00.", "请使用 DD.MM.YYYY:+1000.00 或 DD.MM.YYYY:-1000.00 格式。",
    ),
    "Сумма движения должна быть ненулевой, конечной, меньше 1e20 по модулю и не длиннее 18 дробных знаков": (
        "Enter a finite, nonzero amount with absolute value below 1e20 and up to 18 decimal places.",
        "出入金金额必须是非零有限数，绝对值小于 1e20，最多保留 18 位小数。",
    ),
    "Дата движения должна быть в формате дд.мм.гггг, дд.мм.гг или гггг-мм-дд": (
        "Use DD.MM.YYYY, DD.MM.YY or YYYY-MM-DD for the transaction date.",
        "出入金日期格式为 DD.MM.YYYY、DD.MM.YY 或 YYYY-MM-DD。",
    ),
    "Ручное движение должно быть позже начальной оценки": (
        "Cash flows must occur after the opening valuation.", "出入金时间必须晚于期初估值时间。",
    ),
    "Дата ручного движения находится вне выбранного периода": (
        "The cash flow falls outside the selected period.", "出入金日期超出所选期间。",
    ),
    "Для ручных движений нужны стартовый капитал и его дата": (
        "Enter the starting capital and its date for manual cash flows.", "手动录入出入金时，请填写期初资金及其日期。",
    ),
    "Начало ручного журнала должно быть раньше конечной оценки": (
        "The manual ledger must start before the closing valuation.", "手动账本的起始时间必须早于期末估值时间。",
    ),
    "Для ручного журнала требуется трёхбуквенная валюта счёта": (
        "Enter a three-letter account currency code for the manual ledger.", "请为手动账本填写三位字母的账户币种代码。",
    ),

    # File analysis and the optional JSON sidecar.
    "Выберите существующий файл Excel, CSV или TSV.": ("Select an existing Excel, CSV or TSV file.", "请选择已有的 Excel、CSV 或 TSV 文件。"),
    "Выберите существующий файл для анализа.": ("Choose an existing file to analyze.", "请选择已有文件进行分析。"),
    "В книге нет листов": ("The workbook has no sheets.", "工作簿中没有工作表。"),
    "Поддерживаются файлы .xlsx, .csv и .tsv": ("Supported formats: .xlsx, .csv and .tsv.", "支持 .xlsx、.csv 和 .tsv 格式。"),
    "Стартовый капитал не может быть отрицательным": ("Starting capital cannot be negative.", "期初资金不能为负数。"),
    "Стартовый капитал отличается от записанного в оценке портфеля": (
        "Starting capital differs from the value in the portfolio report.", "输入的期初资金与投资组合报表中的金额不符。",
    ),
    "Некорректный JSON отчёта": ("Invalid report JSON.", "报表的 JSON 文件无效。"),
    "требуются колонки ключ и значение": ("the columns 'ключ' and 'значение' are required", "需要“ключ”和“значение”两列"),
    "повторяющаяся или некорректная часть параметра": (
        "duplicate or invalid parameter fragment", "参数片段重复或无效",
    ),
    "неполные или неоднозначные части параметра": (
        "incomplete or ambiguous parameter fragments", "参数片段不完整或有歧义",
    ),
    "причины неполноты должны быть текстом": (
        "reasons for missing data must be text", "数据缺失原因必须为文本",
    ),
    "не указана полнота комиссий": ("fee completeness is unspecified", "未注明手续费数据是否完整"),
    "неверная структура показателей риска": ("invalid risk metric structure", "风险指标结构无效"),
    "неверный или повторяющийся показатель риска": ("invalid or duplicate risk metric", "风险指标无效或重复"),
    "Не удалось создать новое имя итогового отчёта": (
        "Could not create a unique report filename.", "无法为报表生成不重复的文件名。",
    ),
    "Префикс отчёта должен быть именем файла без пути": (
        "The report prefix must be a filename without a path.", "报表前缀应为文件名，不得包含路径。",
    ),
    "Некорректная валюта результата портфеля": ("Invalid portfolio currency.", "投资组合币种无效。"),
    "Некорректный статус результата портфеля": ("Invalid portfolio return status.", "投资组合收益状态无效。"),
    "Некорректный источник внешних движений": ("Invalid source of external cash flows.", "外部资金流来源无效。"),
    "Окончание оценки портфеля должно быть позже начала": (
        "The portfolio valuation must end after it starts.", "投资组合估值的结束时间必须晚于开始时间。",
    ),
    "Некорректная длительность результата портфеля": ("Invalid performance period.", "投资组合收益期间无效。"),
    "В полном результате портфеля отсутствует журнал внешних потоков": (
        "The portfolio report has no external cash flow ledger.", "投资组合报表缺少外部资金流水。",
    ),
    "Некорректный журнал внешних потоков портфеля": ("Invalid external cash flow ledger.", "外部资金流水无效。"),
    "Некорректная запись внешнего потока портфеля": ("Invalid external cash flow entry.", "外部资金流水记录无效。"),
    "Внешний поток находится вне периода оценки портфеля": (
        "Cash flow outside the valuation period.", "资金流日期超出投资组合估值期间。",
    ),
    "Внешний поток портфеля требует валютного пересчёта": (
        "Convert cash flows to the portfolio currency.", "请将资金流金额换算为投资组合币种。",
    ),
    "В полном результате портфеля отсутствуют суммы": ("Portfolio amounts are missing.", "缺少投资组合金额。"),
    "В полном результате портфеля отсутствуют даты или длительность": (
        "Portfolio dates or duration are missing.", "缺少投资组合估值日期或时长。",
    ),
    "Некорректный стартовый капитал или внешние потоки": (
        "Invalid starting capital or external cash flows.", "期初资金或外部资金流无效。",
    ),
    "Внешние потоки портфеля не сходятся с журналом": (
        "Portfolio cash flows do not match the ledger.", "投资组合资金流与流水记录不符。",
    ),
    "Прибыль портфеля не сходится с капиталом и внешними потоками": (
        "Portfolio profit does not match capital and cash flows.", "投资组合利润与资金及出入金记录不符。",
    ),

    # Command-line help, prompts and argument validation.
    "API-токен Финама; по умолчанию из F.INVEST_TOKEN": (
        "Finam API token. Defaults to F.INVEST_TOKEN.", "Finam API 令牌，默认从 F.INVEST_TOKEN 读取。",
    ),
    "Анализ готового Excel без API брокера": (
        "Analyze a saved report without a broker connection.", "无需连接券商即可分析已保存的报表。",
    ),
    "Аналитика и графики после выгрузки": ("Analyze and chart exported trades.", "导出后分析交易并生成图表。"),
    "Текущий портфель, переоценка позиций и доходность с учётом денежных потоков": (
        "Current portfolio, marked-to-market positions and returns adjusted for cash flows.",
        "当前投资组合、持仓重估和考虑资金流后的收益率。",
    ),
    "Каталог результатов": ("Output folder", "输出文件夹"),
    "Начальный капитал для относительных метрик": (
        "Starting capital for relative metrics", "用于计算相对指标的期初资金",
    ),
    "Дата стартового капитала для текущего портфеля, dd.mm.yy": (
        "Starting capital date for the current portfolio, DD.MM.YY", "当前投资组合的期初资金日期，格式为 DD.MM.YY",
    ),
    "Внешние движения: из брокера или полный ручной журнал": (
        "External cash flows from the broker or a complete manual ledger.", "从券商获取外部资金流，或手动录入完整流水。",
    ),
    "Ручное движение dd.mm.yyyy:+1000 или dd.mm.yyyy:-500; повторяется для каждой операции": (
        "Manual cash flow, DD.MM.YYYY:+1000 or DD.MM.YYYY:-500. Repeat for each transaction.",
        "手动录入出入金，格式为 DD.MM.YYYY:+1000 或 DD.MM.YYYY:-500。每笔交易单独指定一次。",
    ),
    "Начальный капитал должен быть числом.": ("Starting capital must be a number.", "期初资金必须是数字。"),
    "Начальный капитал должен быть конечным неотрицательным числом.": (
        "Starting capital must be a finite, nonnegative number.", "期初资金必须是非负有限数。",
    ),
    "Для ручных движений выбери --cash-flow-mode manual.": (
        "Use --cash-flow-mode manual to enter cash flows.", "手动录入出入金时，请使用 --cash-flow-mode manual。",
    ),
    "Для ручных движений нужен положительный стартовый капитал.": (
        "Manual cash flows require positive starting capital.", "手动录入出入金时，期初资金必须大于零。",
    ),
    "Ручные движения задаются при выгрузке портфеля; --analyze сохраняет журнал из исходного файла.": (
        "Enter cash flows when exporting the portfolio. --analyze keeps the original ledger.",
        "请在导出投资组合时手动录入出入金。--analyze 会保留原始文件中的流水。",
    ),
    "--analyze анализирует файл целиком; параметры брокера и дат к нему не применяются.": (
        "--analyze reads the entire file. Omit broker and date options.",
        "--analyze 会分析整个文件，请勿同时指定券商和日期参数。",
    ),
    "--portfolio получает текущую оценку; исторические даты относятся к выгрузке сделок.": (
        "--portfolio retrieves the current valuation. Historical dates apply to trade exports.",
        "--portfolio 获取当前估值。历史日期仅适用于导出交易。",
    ),
    "Нет доступных счетов.": ("No accounts available.", "没有可用账户。"),
    "\nДоступные счета:\n": ("\nAvailable accounts:\n", "\n可用账户：\n"),
    "\nВыбери номер счета: ": ("\nSelect an account number: ", "\n请选择账户序号："),
    "Нужен номер счета из списка.": ("Enter an account number from the list.", "请输入列表中的账户序号。"),
    "\nНайдены токены нескольких брокеров:": ("\nTokens found for several brokers:", "\n检测到多家券商的令牌："),
    "Выбери брокера: ": ("Select a broker: ", "请选择券商："),
    "Нужен номер брокера из списка.": ("Enter a broker number from the list.", "请输入列表中的券商序号。"),
    "--token используется с --broker finam.": ("Use --token with --broker finam.", "--token 需与 --broker finam 一起使用。"),
    "Указанный account_id не найден среди доступных счетов.": (
        "The specified account_id is unavailable.", "可用账户中没有指定的 account_id。",
    ),
    "Для стартового капитала укажи его дату: --capital-from dd.mm.yy.": (
        "Specify the starting capital date with --capital-from DD.MM.YY.",
        "请使用 --capital-from DD.MM.YY 指定期初资金日期。",
    ),
    "Дата стартового капитала не может быть в будущем.": (
        "The starting capital date cannot be in the future.", "期初资金日期不能晚于今天。",
    ),
    "С даты (dd.mm.yy): ": ("Start date (DD.MM.YY): ", "开始日期（DD.MM.YY）："),
    "По дату (dd.mm.yy): ": ("End date (DD.MM.YY): ", "结束日期（DD.MM.YY）："),
    "Конечная дата раньше начальной.": ("The end date precedes the start date.", "结束日期早于开始日期。"),
    "Конечная дата не может быть в будущем.": ("The end date cannot be in the future.", "结束日期不能晚于今天。"),
    "Для выгрузки сделок стартовый капитал должен относиться к дате --from.": (
        "For trade exports, the starting capital date must match --from.",
        "导出交易时，期初资金日期必须与 --from 相同。",
    ),
    "Для результата исторического периода укажи стартовый капитал": (
        "Enter starting capital to calculate historical returns.", "请提供期初资金以计算历史收益率。",
    ),
    "Ручные движения требуют режима manual": ("Set the cash flow mode to manual.", "请将出入金模式设为 manual。"),
    "Неизвестный источник внешних движений": ("Unknown cash flow source.", "未知的外部资金流来源。"),
    "Установите зависимости интерфейса: uv sync --locked": (
        "Install the desktop dependencies with uv sync --locked.", "请运行 uv sync --locked 安装桌面界面依赖项。",
    ),

    # Broker connections and data checks.
    "datetime должен быть timezone-aware": ("The date and time must include a time zone.", "日期和时间必须包含时区。"),
    "Начало периода должно быть раньше окончания": (
        "The start date must precede the end date.", "开始日期必须早于结束日期。",
    ),
    "Начало истории потоков должно быть раньше окончания": (
        "The start of the cash flow history must precede its end.", "资金流水的开始时间必须早于结束时间。",
    ),
    "Портфель: API вернул ответ без объекта": (
        "Portfolio: the API response did not contain an object.", "投资组合：API 响应中没有对象。",
    ),
    "БКС: дата должна содержать часовой пояс": ("BCS: the date must include a time zone.", "BCS：日期必须包含时区。"),
    "БКС: base_url должен быть HTTPS-адресом API": (
        "BCS: base_url must be an HTTPS API URL.", "BCS：base_url 必须是 HTTPS API 地址。",
    ),
    "БКС: запрос к Trade API не выполнен.": ("BCS: Trade API request failed.", "BCS：Trade API 请求失败。"),
    "БКС: API вернул некорректный JSON.": ("BCS: invalid JSON response.", "BCS：API 返回的 JSON 无效。"),
    "БКС: API вернул неожиданный формат ответа.": (
        "BCS: unexpected API response format.", "BCS：API 响应格式异常。",
    ),
    "БКС: в ответе авторизации отсутствует access-токен.": (
        "BCS: authorization response has no access token.", "BCS：授权响应中缺少访问令牌。",
    ),
    "БКС: ответ API относится к другому счёту.": (
        "BCS: the API response is for a different account.", "BCS：API 返回了其他账户的数据。",
    ),
    "БКС: API не вернул номер счёта. Для пустого портфеля укажите account_id в секции [bcs] файла config.toml.": (
        "BCS: no account number returned. For an empty portfolio, set account_id under [bcs] in config.toml.",
        "BCS：API 未返回账户编号。若投资组合为空，请在 config.toml 的 [bcs] 部分设置 account_id。",
    ),
    "БКС: токен привязан к другому счёту.": (
        "BCS: the token belongs to a different account.", "BCS：该令牌已绑定其他账户。",
    ),
    "БКС: в портфеле неизвестный срок расчётов.": (
        "BCS: unknown portfolio settlement period.", "BCS：投资组合的结算周期未知。",
    ),
    "БКС: в портфеле противоречивые данные по одной позиции.": (
        "BCS: conflicting data for the same position.", "BCS：同一持仓的数据相互矛盾。",
    ),
    "БКС: история сделок содержит некорректные параметры страниц.": (
        "BCS: invalid trade history pagination.", "BCS：交易历史的分页参数无效。",
    ),
    "БКС: при выгрузке получена пустая страница сделок.": (
        "BCS: an empty page of trades was returned.", "BCS：导出时返回了空白交易页。",
    ),
    "БКС: в сделке отсутствует обязательное поле.": (
        "BCS: a trade is missing a required field.", "BCS：交易记录缺少必填字段。",
    ),
    "БКС: повторная сделка в ответе API. Повторите выгрузку.": (
        "BCS: duplicate trade in the API response. Retry the export.", "BCS：API 返回了重复的交易记录，请重新导出。",
    ),
    "БКС: количество строк изменилось при выгрузке. Повторите выгрузку.": (
        "BCS: the row count changed during export. Retry the export.", "BCS：导出期间行数发生变化，请重新导出。",
    ),
    "JWT Finam истёк или недействителен. Укажи новый JWT или API-токен.": (
        "Your Finam JWT has expired or is invalid. Enter a new JWT or API token.",
        "Finam JWT 已过期或无效。请输入新的 JWT 或 API 令牌。",
    ),
    "Finam: в ответе авторизации отсутствует JWT": (
        "Finam: authorization response has no JWT.", "Finam：授权响应中缺少 JWT。",
    ),
    "Finam: API вернул JSON без объекта": ("Finam: expected a JSON object.", "Finam：API 未返回 JSON 对象。"),
    "Finam: некорректный список account_ids": ("Finam: invalid account_ids list.", "Finam：account_ids 列表无效。"),
    "Finam: получен другой счёт вместо запрошенного": (
        "Finam: the returned account does not match the request.", "Finam：返回的账户与请求的账户不符。",
    ),
    "Finam: некорректный список позиций счёта": ("Finam: invalid positions list.", "Finam：账户持仓列表无效。"),
    "Finam: некорректный список сделок": ("Finam: invalid trade list.", "Finam：交易列表无效。"),
    "Finam вернул сделку за пределами запрошенного интервала": (
        "Finam returned a trade outside the requested period.", "Finam 返回了指定时间范围以外的交易。",
    ),
    "Finam вернул сделку другого счёта": ("Finam returned a trade from another account.", "Finam 返回了其他账户的交易。"),
    "Finam: лимит истории внутри одной микросекунды; полная выгрузка не подтверждена": (
        "Finam: the history limit was reached within one microsecond. The export may be incomplete.",
        "Finam：一微秒内的历史记录数已达上限，导出数据可能不完整。",
    ),
    "Finam: ожидается инструмент symbol@MIC": (
        "Finam: expected an instrument in symbol@MIC format.", "Finam：证券代码应使用 symbol@MIC 格式。",
    ),
    "Finam: отсутствует валюта исторической сделки": (
        "Finam: a historical trade has no currency.", "Finam：历史交易缺少币种。",
    ),
    "Finam: в исторической сделке отсутствует комиссия": (
        "Finam: a historical trade has no commission data.", "Finam：历史交易缺少佣金数据。",
    ),
    "Finam: валюта комиссии отличается от валюты цены; требуется пересчёт валют": (
        "Finam: commission and price are in different currencies. Conversion is required.",
        "Finam：佣金币种与计价币种不同，需要换算。",
    ),
    "Finam: требуется account_id": ("Finam: account_id is required.", "Finam：必须提供 account_id。"),
    "Finam: trade_id должен быть строкой или целым числом": (
        "Finam: trade_id must be a string or integer.", "Finam：trade_id 必须是字符串或整数。",
    ),
    "Finam: противоречивые данные для одного trade_id": (
        "Finam: conflicting data for the same trade_id.", "Finam：同一 trade_id 的数据相互矛盾。",
    ),
    "Finam: история содержит разные валюты; общий P&L без пересчёта валют недопустим": (
        "Finam: convert all trades to one currency before calculating total P&L.",
        "Finam：交易涉及多种币种，须换算为同一币种后才能计算总盈亏。",
    ),
    "Finam Reports API требует положительный числовой account_id в диапазоне int64": (
        "Finam Reports API requires a positive integer account_id in the int64 range.",
        "Finam Reports API 要求 account_id 为 int64 范围内的正整数。",
    ),
    "Finam: некорректная ссылка на брокерский отчёт": (
        "Finam: invalid broker report URL.", "Finam：券商报表链接无效。",
    ),
    "Finam: загрузка отчёта разрешена только по HTTPS с доменов finam.ru": (
        "Finam: reports can only be downloaded over HTTPS from finam.ru domains.",
        "Finam：只能通过 HTTPS 从 finam.ru 域名下载报表。",
    ),
    "Finam: время ожидания брокерского отчёта истекло; повтори запрос позже": (
        "Finam: timed out waiting for the broker report. Try again later.", "Finam：等待券商报表超时，请稍后重试。",
    ),
    "Finam: в ответе отсутствует статус брокерского отчёта": (
        "Finam: missing broker report status.", "Finam：响应中缺少券商报表状态。",
    ),
    "Finam: получен статус другого брокерского отчёта": (
        "Finam: status belongs to a different report.", "Finam：返回了其他报表的状态。",
    ),
    "Finam: брокерский отчёт относится к другому счёту": (
        "Finam: report belongs to a different account.", "Finam：报表属于其他账户。",
    ),
    "Finam: генерация брокерского отчёта завершилась ошибкой": (
        "Finam: failed to generate the broker report.", "Finam：生成券商报表失败。",
    ),
    "Finam: созданный брокерский отчёт не найден": ("Finam: generated report not found.", "Finam：找不到生成的报表。"),
    "Finam: API вернул неизвестный статус брокерского отчёта": (
        "Finam: unknown broker report status.", "Finam：API 返回了未知的券商报表状态。",
    ),
    "Finam: не удалось скачать брокерский отчёт": ("Finam: report download failed.", "Finam：券商报表下载失败。"),
    "Finam: слишком много перенаправлений при загрузке брокерского отчёта": (
        "Finam: too many redirects while downloading the report.", "Finam：下载报表时重定向次数过多。",
    ),
    "Finam: перенаправление отчёта не содержит адреса": (
        "Finam: redirect has no destination URL.", "Finam：报表重定向缺少目标地址。",
    ),
    "Finam: скачан пустой брокерский отчёт": ("Finam: the downloaded report is empty.", "Finam：下载的券商报表为空。"),
    "Finam: размер периода отчёта должен быть от 1 до 92 дней": (
        "Finam: the report period must be 1–92 days.", "Finam：报表周期须为 1 至 92 天。",
    ),
    "Finam: API не вернул идентификатор брокерского отчёта": (
        "Finam: API returned no report ID.", "Finam：API 未返回报表编号。",
    ),
    "Finam: получен портфель другого счёта": (
        "Finam: portfolio belongs to a different account.", "Finam：返回了其他账户的投资组合。",
    ),
    "Finam: для американского счёта укажи base_currency=USD как валюту учёта; API не пересчитывает equity": (
        "Finam: use base_currency=USD for a US account. The API does not convert equity.",
        "Finam：美股账户请设置 base_currency=USD。API 不会换算账户权益。",
    ),
    "Finam: валюта учёта MC/FORTS — RUB; base_currency не выполняет пересчёт equity": (
        "Finam: MC/FORTS uses RUB. Setting base_currency does not convert equity.",
        "Finam：MC/FORTS 以 RUB 计价。设置 base_currency 不会换算账户权益。",
    ),
    "Finam: отсутствует symbol@MIC позиции": ("Finam: position has no symbol@MIC.", "Finam：持仓缺少 symbol@MIC。"),
    "Finam: транзакция вне запрошенного интервала, полнота истории не подтверждена": (
        "Finam: a transaction falls outside the requested period. History may be incomplete.",
        "Finam：有交易超出指定时间范围，历史记录可能不完整。",
    ),
    "Finam: транзакция другого счёта": ("Finam: transaction belongs to a different account.", "Finam：交易属于其他账户。"),
    "Finam: лимит транзакций внутри одной микросекунды, полнота истории не подтверждена": (
        "Finam: the transaction limit was reached within one microsecond. History may be incomplete.",
        "Finam：一微秒内的交易笔数已达上限，历史记录可能不完整。",
    ),
    "Finam: знак ввода/вывода противоречит категории транзакции": (
        "Finam: the cash flow sign conflicts with the transaction category.", "Finam：出入金金额的正负号与交易类别不符。",
    ),
    "Finam: получены данные другого счёта при проверке начала истории": (
        "Finam: data from a different account was returned when checking the start of the history.",
        "Finam：检查历史起点时收到了其他账户的数据。",
    ),
    "Finam: невозможно различить денежные операции с повторяющимся идентификатором": (
        "Finam: duplicate IDs prevent distinguishing cash transactions.", "Finam：资金流水编号重复，无法区分各笔交易。",
    ),
    "T-Bank: GetPortfolio поддерживает базовую валюту RUB, USD или EUR": (
        "T-Bank: GetPortfolio supports RUB, USD or EUR as the base currency.",
        "T-Bank：GetPortfolio 支持的基准货币为 RUB、USD 或 EUR。",
    ),
    "T-Bank: получен портфель другого счёта": (
        "T-Bank: portfolio belongs to a different account.", "T-Bank：返回了其他账户的投资组合。",
    ),
    "T-Bank: загрузка позиций ещё не завершена, повтори запрос позже": (
        "T-Bank: positions are still loading. Try again later.", "T-Bank：持仓仍在加载，请稍后重试。",
    ),
    "T-Bank: валюта стоимости портфеля не совпадает с запрошенной": (
        "T-Bank: portfolio currency differs from the requested currency.", "T-Bank：投资组合的币种与请求的币种不符。",
    ),
    "T-Bank: отсутствует идентификатор или тип позиции": (
        "T-Bank: missing position ID or type.", "T-Bank：缺少持仓编号或类型。",
    ),
    "T-Bank: операция вне запрошенного интервала": (
        "T-Bank: transaction outside the requested period.", "T-Bank：交易超出指定时间范围。",
    ),
    "T-Bank: операция другого счёта": ("T-Bank: transaction belongs to a different account.", "T-Bank：交易属于其他账户。"),
    "T-Bank: в истории присутствует операция с неподтверждённым исполнением": (
        "T-Bank: the history includes a transaction with unconfirmed execution.", "T-Bank：历史记录中有执行状态未确认的交易。",
    ),
    "T-Bank: некорректный признак продолжения истории": (
        "T-Bank: invalid history continuation flag.", "T-Bank：历史记录的续页标记无效。",
    ),
    "T-Bank: отсутствует или повторяется курсор, полнота истории не подтверждена": (
        "T-Bank: missing or repeated cursor. History may be incomplete.", "T-Bank：分页游标缺失或重复，历史记录可能不完整。",
    ),
    "T-Bank: знак ввода/вывода противоречит типу операции": (
        "T-Bank: the cash flow sign conflicts with the transaction type.", "T-Bank：出入金金额的正负号与交易类型不符。",
    ),

    # Configuration, accounting and valuation history.
    "Finam: transaction_limit должен быть положительным": (
        "Finam: transaction_limit must be positive.", "Finam：transaction_limit 必须大于零。",
    ),
    "Finam: report_timeout_seconds должен быть положительным числом": (
        "Finam: report_timeout_seconds must be positive.", "Finam：report_timeout_seconds 必须大于零。",
    ),
    "Finam: report_poll_seconds должен быть положительным числом": (
        "Finam: report_poll_seconds must be positive.", "Finam：report_poll_seconds 必须大于零。",
    ),
    "Finam: request_interval_seconds должен быть конечным неотрицательным числом": (
        "Finam: request_interval_seconds must be finite and nonnegative.",
        "Finam：request_interval_seconds 必须是非负有限数。",
    ),
    "Finam: timeout, trade_limit и history_window_days должны быть положительными": (
        "Finam: timeout, trade_limit and history_window_days must be positive.",
        "Finam：timeout、trade_limit 和 history_window_days 必须大于零。",
    ),
    "Finam price_multipliers должен быть таблицей symbol@MIC -> множитель": (
        "Finam: price_multipliers must map symbol@MIC to a multiplier.",
        "Finam：price_multipliers 必须是 symbol@MIC 与乘数的映射表。",
    ),
    "Finam price_multipliers: нужен symbol@MIC и положительный множитель": (
        "Finam: price_multipliers requires symbol@MIC and a positive multiplier.",
        "Finam：price_multipliers 需要 symbol@MIC 和正数乘数。",
    ),
    "Finam: точность времени превышает наносекунды": (
        "Finam: timestamp precision exceeds nanoseconds.", "Finam：时间戳精度超过纳秒。",
    ),
    "Finam: вариационная маржа отчёта должна быть в RUB": (
        "Finam: variation margin must be reported in RUB.", "Finam：报表中的变动保证金必须以 RUB 计价。",
    ),
    "Неизвестный режим восстановления истории": ("Unknown history reconstruction mode.", "未知的历史记录重建模式。"),
    "lookback_days не может быть отрицательным": ("lookback_days cannot be negative.", "lookback_days 不能为负数。"),
    "Finam: для полной истории нужна дата открытия счёта или первой сделки; выбери lookback явно": (
        "Finam: full history requires the account opening date or first trade date. Select lookback explicitly.",
        "Finam：完整历史记录需要开户日期或首笔交易日期。请明确选择 lookback 模式。",
    ),
    "Finam: позиция должна содержать инструмент symbol@MIC": (
        "Finam: positions require symbol@MIC.", "Finam：持仓必须包含 symbol@MIC。",
    ),
    "Finam: комиссии фьючерсов должны быть в RUB": (
        "Finam: futures commissions must be in RUB.", "Finam：期货佣金必须以 RUB 计价。",
    ),
    "Finam: закрытые сделки с акциями должны быть в RUB для общего результата": (
        "Finam: closed equity trades must be in RUB to calculate total P&L.",
        "Finam：已平仓的股票交易须以 RUB 计价才能计算总盈亏。",
    ),
    "Finam: результат фьючерсов по отчётам доступен за полные календарные дни": (
        "Finam: report-based futures P&L is available only for full calendar days.",
        "Finam：只能按完整的自然日计算报表中的期货盈亏。",
    ),
    "Finam: отчёт содержит некорректную вариационную маржу": (
        "Finam: invalid variation margin in the report.", "Finam：报表中的变动保证金无效。",
    ),
    "Исключающая граница периода должна быть позже даты конечной оценки": (
        "The exclusive end date must follow the closing valuation.", "区间结束日期（不含）必须晚于期末估值日期。",
    ),
    "Некорректные пояснения результата портфеля": ("Invalid portfolio result notes.", "投资组合结果说明无效。"),
    "В истории стоимости указана дата без часового пояса": (
        "A valuation date has no time zone.", "历史估值日期缺少时区。",
    ),
    "В истории стоимости указана некорректная сумма": (
        "Valuation history contains an invalid amount.", "历史估值中存在无效金额。",
    ),
    "Не удалось прочитать сохранённую историю стоимости": (
        "Could not read the saved valuation history.", "无法读取已保存的历史估值。",
    ),
    "Сохранённая история относится к другому счёту или формату": (
        "Saved history is for a different account or uses a different format.", "已保存的历史记录属于其他账户或格式不符。",
    ),
    "Некорректная структура истории стоимости": ("Invalid valuation history format.", "历史估值格式无效。"),
    "Некорректная валюта сохранённой оценки": ("Invalid currency in a saved valuation.", "已保存的估值币种无效。"),
    "В истории стоимости нарушена последовательность наблюдений": (
        "Historical valuations are out of order.", "历史估值的时间顺序有误。",
    ),
    "История содержит оценку из будущего: проверь часы компьютера": (
        "The history contains a future valuation. Check the system clock.", "历史记录中有未来的估值，请检查系统时间。",
    ),
    "Для одного времени получены разные оценки портфеля": (
        "Conflicting portfolio valuations for the same time.", "同一时点的投资组合估值不一致。",
    ),
    "Исторический отчёт Финама подтверждает только конец календарного дня по Москве; выбери timezone=Europe/Moscow": (
        "Finam historical reports use end-of-day Moscow time. Set timezone=Europe/Moscow.",
        "Finam 历史报表只提供莫斯科时间的日终估值。请设置 timezone=Europe/Moscow。",
    ),
    "Историческая оценка выражена в другой валюте": (
        "The historical valuation uses a different currency.", "历史估值使用其他币种。",
    ),
    "Историческая оценка портфеля этого брокера пока не поддерживается": (
        "Historical portfolio valuations are unavailable for this broker.", "暂不支持该券商的历史投资组合估值。",
    ),
    "Для исторической оценки требуется прошедшая календарная дата": (
        "Choose a past date for a historical valuation.", "请选择过去的日期来获取历史估值。",
    ),
    "Историческая оценка ФИНАМ поддерживается только в RUB": (
        "Finam historical valuations are available only in RUB.", "Finam 历史估值仅支持 RUB。",
    ),

    # Position records.
    "cash должен содержать CashBalance": ("cash entries must be CashBalance objects.", "cash 必须包含 CashBalance 对象。"),
    "cost_basis: знак должен соответствовать направлению позиции": (
        "cost_basis sign must match the position direction.", "cost_basis 的正负号必须与持仓方向一致。",
    ),
    "id должен быть строкой": ("id must be a string.", "id 必须是字符串。"),
    "kind: ожидается external, income, fee, tax или other": (
        "kind must be external, income, fee, tax or other.", "kind 必须为 external、income、fee、tax 或 other。",
    ),
    "positions должен содержать PortfolioPosition": (
        "positions must contain PortfolioPosition objects.", "positions 必须包含 PortfolioPosition 对象。",
    ),
    "quantity_includes_pending_orders должен быть bool или None": (
        "quantity_includes_pending_orders must be bool or None.", "quantity_includes_pending_orders 必须为 bool 或 None。",
    ),
    "Позиции одного инструмента должны быть объединены до анализа": (
        "Combine positions in the same instrument before analysis.", "分析前请合并同一品种的持仓。",
    ),
    "Требуются account_id и broker": ("Both account_id and broker are required.", "必须同时提供 account_id 和 broker。"),

    # Variation margin and historical Finam reports.
    "В таблице ПФИ отсутствует явно указанная валюта ВМ": (
        "The derivatives table does not specify the variation margin currency.", "衍生品表未注明变动保证金币种。",
    ),
    "В таблице вариационной маржи отсутствует явно указанная валюта": (
        "The variation margin table does not specify a currency.", "变动保证金表未注明币种。",
    ),
    "Валюта строки противоречит валюте заголовка": ("The row currency conflicts with the column header.", "该行的币种与列标题不符。"),
    "Колонки зачисления и списания должны быть неотрицательными": (
        "Credit and debit amounts must be nonnegative.", "入账和扣款金额均不能为负数。",
    ),
    "Неоднозначная колонка инструмента в таблице ПФИ": (
        "Ambiguous instrument column in the derivatives table.", "无法确定衍生品表中的品种列。",
    ),
    "Неоднозначные колонки фактической/плановой ВМ": (
        "Ambiguous actual and planned variation margin columns.", "无法区分实际和预计变动保证金列。",
    ),
    "Отсутствует валюта ВМ в таблице ПФИ": ("The derivatives table lacks the variation margin currency.", "衍生品表缺少变动保证金币种。"),
    "Отсутствует валюта вариационной маржи": ("Missing variation margin currency.", "缺少变动保证金币种。"),
    "Отсутствует инструмент ВМ в таблице ПФИ": (
        "The derivatives table lacks the instrument for variation margin.", "衍生品表缺少变动保证金对应的品种。",
    ),
    "Отсутствует инструмент вариационной маржи": ("Missing instrument for variation margin.", "缺少变动保证金对应的品种。"),
    "ФИНАМ: даты колонок не подтверждают однодневную историческую оценку": (
        "Finam: column dates do not confirm a single-day valuation.", "Finam：列日期无法确认估值仅覆盖一天。",
    ),
    "ФИНАМ: историческая оценка не содержит полного состава капитала": (
        "Finam: the historical valuation omits some equity components.", "Finam：历史估值缺少部分资金构成明细。",
    ),
    "ФИНАМ: исторический отчёт должен охватывать только выбранный день": (
        "Finam: the historical report must cover only the selected day.", "Finam：历史报表只能包含所选日期当天的数据。",
    ),
    "ФИНАМ: исторический отчёт не подтверждает выбранный счёт": (
        "Finam: the historical report does not confirm the selected account.", "Finam：历史报表无法确认所选账户。",
    ),
    "ФИНАМ: итог исторической оценки не сходится с денежными компонентами": (
        "Finam: historical valuation total does not match its components.", "Finam：历史估值总额与各项金额之和不符。",
    ),
    "ФИНАМ: не найден единственный итог оценки состояния счёта в RUB": (
        "Finam: expected a single account valuation total in RUB.", "Finam：应有且仅有一个以 RUB 计价的账户估值总额。",
    ),
    "ФИНАМ: не определена колонка оценки на конец выбранного дня": (
        "Finam: could not identify the closing value column for the selected day.", "Finam：找不到所选日期的日终估值列。",
    ),
    "ФИНАМ: неизвестная компонента исторической оценки счёта": (
        "Finam: unknown component in the historical account valuation.", "Finam：历史账户估值包含未知项目。",
    ),
    "ФИНАМ: некорректная дата исторического отчёта": ("Finam: invalid historical report date.", "Finam：历史报表日期无效。"),
    "ФИНАМ: некорректная денежная сумма в исторической оценке": (
        "Finam: invalid amount in the historical valuation.", "Finam：历史估值中的金额无效。",
    ),
    "ФИНАМ: неоднозначный итог исторической оценки": ("Finam: ambiguous historical valuation total.", "Finam：无法确定历史估值总额。"),
    "ФИНАМ: неполные или повторяющиеся компоненты исторической оценки": (
        "Finam: missing or duplicate historical valuation components.", "Finam：历史估值项目缺失或重复。",
    ),
    "ФИНАМ: получено неоднозначное число однодневных исторических отчётов": (
        "Finam: expected a single historical report for the selected day.", "Finam：所选日期应对应一份单日历史报表。",
    ),

    # Cash flow history and portfolio consistency.
    "Для ручного движения требуется календарная дата": ("Enter a calendar date for the manual cash flow.", "请为手动出入金记录输入日期。"),
    "Ручной журнал должен содержать ManualCashFlow": (
        "Manual ledger entries must be ManualCashFlow objects.", "手动流水必须包含 ManualCashFlow 对象。",
    ),
    "flows должен содержать CashFlow": ("flows must contain CashFlow objects.", "flows 必须包含 CashFlow 对象。"),
    "quote_max_age должен быть неотрицательным timedelta": (
        "quote_max_age must be a nonnegative timedelta.", "quote_max_age 必须是非负的 timedelta。",
    ),
    "Время котировки не может быть позже снимка портфеля": (
        "Quote time cannot be later than the portfolio snapshot.", "报价时间不能晚于投资组合快照时间。",
    ),
    "Денежная операция не может быть позже снимка портфеля": (
        "Cash transactions cannot follow the portfolio snapshot.", "资金交易时间不能晚于投资组合快照时间。",
    ),
    "Денежная операция раньше заявленного начала полного журнала": (
        "A cash transaction predates the start of the complete ledger.", "一笔资金交易早于完整流水的起始日期。",
    ),
    "Денежное значение не помещается в Decimal(38,18)": (
        "Amount exceeds Decimal(38,18) precision.", "金额超出 Decimal(38,18) 的精度范围。",
    ),
    "Для денежных потоков требуется время снимка с часовым поясом": (
        "Cash flows require a snapshot time with a time zone.", "计算资金流需要包含时区的快照时间。",
    ),
    "Для полного журнала требуется дата начала истории счёта": (
        "The complete ledger requires the start date of account history.", "完整流水需要账户历史的起始日期。",
    ),
    "Некорректная дата начала полного журнала": ("Invalid start date for the complete ledger.", "完整流水的起始日期无效。"),
    "Противоречивые денежные операции с одинаковым id": (
        "Conflicting cash transactions share the same id.", "同一 id 的资金流水记录相互矛盾。",
    ),
    "Средняя цена акции или фонда не может быть отрицательной": (
        "Average stock or fund price cannot be negative.", "股票或基金的平均价格不能为负数。",
    ),
    "Требуется PortfolioSnapshot": ("A PortfolioSnapshot is required.", "需要 PortfolioSnapshot 对象。"),
    "Цена акции или фонда не может быть отрицательной": ("Stock or fund price cannot be negative.", "股票或基金价格不能为负数。"),

    # Rankings and risk calculations.
    "В рейтинге отсутствует тикер": ("Missing ticker in the ranking.", "排名中缺少证券代码。"),
    "Для рейтинга открытых позиций требуются тикер, unrealized_pnl и valuation_currency": (
        "Ranking open positions requires ticker, unrealized_pnl and valuation_currency.", "持仓排名需要 ticker、unrealized_pnl 和 valuation_currency。",
    ),
    "Для рейтинга требуются строки результата с датой, тикером, gross_pnl и net_pnl": (
        "Rankings require date, ticker, gross_pnl and net_pnl in each row.", "排名数据的每一行都需要 date、ticker、gross_pnl 和 net_pnl。",
    ),
    "Размер рейтинга должен быть положительным целым числом": ("Ranking size must be a positive integer.", "排名数量必须是正整数。"),
    "Рейтинг содержит некорректную дату": ("Invalid date in the ranking.", "排名中的日期无效。"),
    "Рейтинг содержит некорректный денежный результат": ("Invalid monetary result in the ranking.", "排名中的盈亏金额无效。"),
    "Риск: дата стартового капитала должна быть раньше текущей оценки": (
        "Risk: starting capital must predate the current valuation.", "风险：期初资金日期必须早于当前估值日期。",
    ),
    "Риск: история стоимости должна быть списком наблюдений": (
        "Risk: valuation history must be a list of observations.", "风险：历史估值必须是观测值列表。",
    ),
    "Риск: наблюдение из будущего или в другой валюте": (
        "Risk: a valuation is in the future or in another currency.", "风险：估值日期在未来或币种不一致。",
    ),
    "Риск: начало периода должно быть раньше окончания": (
        "Risk: the start date must precede the end date.", "风险：开始日期必须早于结束日期。",
    ),
    "Риск: некорректная дата дневного результата": ("Risk: invalid date for a daily result.", "风险：每日盈亏的日期无效。"),
    "Риск: некорректное наблюдение стоимости": ("Risk: invalid historical valuation.", "风险：历史估值无效。"),
    "Риск: противоречивые оценки в одно время": ("Risk: conflicting valuations for the same time.", "风险：同一时点的估值不一致。"),
    "Риск: результаты должны быть DataFrame": ("Risk: results must be a DataFrame.", "风险：结果必须是 DataFrame。"),
    "Риск: результаты должны содержать date и net_pnl": (
        "Risk: results must include date and net_pnl.", "风险：结果必须包含 date 和 net_pnl。",
    ),
    "Риск: стартовый капитал должен быть неотрицательным": ("Risk: starting capital must be nonnegative.", "风险：期初资金必须为非负数。"),
    "Риск: стартовый капитал не может быть отрицательным": ("Risk: starting capital cannot be negative.", "风险：期初资金不能为负数。"),
}


_BROKERS = {"Финам": "Finam", "Т-Банк": "T-Bank", "БКС": "BCS"}
for _source, _name in _BROKERS.items():
    _MESSAGES[f"Подключение: {_source}"] = (f"Connecting to {_name}…", f"正在连接 {_name}…")
    _MESSAGES[f"Брокер: {_source}"] = (f"Broker: {_name}", f"券商：{_name}")
    _MESSAGES[f"Загрузка и сопоставление сделок: {_source}"] = (
        f"Loading and matching trades from {_name}…", f"正在加载并匹配 {_name} 的交易…",
    )


# Match complete messages. Captured values are data, never format strings.
_PATTERNS = (
    (r"Неизвестный брокер '(.+)'\. Доступны: (.+)",
     "Unknown broker '{0}'. Available brokers: {1}", "未知券商“{0}”。可用券商：{1}"),
    (r"Счета загружены: (\d+)\.", "Accounts loaded: {0}.", "已加载 {0} 个账户。"),
    (r"Не найден config\.toml: (.+)", "config.toml not found: {0}", "找不到 config.toml：{0}"),
    (r"Файл не найден: (.+)", "File not found: {0}", "找不到文件：{0}"),
    (r"Для анализа чистого отчёта нужен JSON рядом с Excel: (.+)",
     "Place {0} in the same folder as the Excel report to analyze it.",
     "请将 {0} 与 Excel 报表放在同一文件夹中再进行分析。"),
    (r"Повторяющаяся колонка: (.+)", "Duplicate column: {0}", "列名重复：{0}"),
    (r"Не хватает колонок: (.+)", "Missing columns: {0}", "缺少列：{0}"),
    (r"Строка (\d+), ticker: требуется непустой тикер", "Row {0}: ticker is required.", "第 {0} 行：证券代码不能为空。"),
    (r"Строка (\d+), event_type: требуется непустой тип результата",
     "Row {0}: event_type is required.", "第 {0} 行：event_type 不能为空。"),
    (r"Строка (\d+), date: некорректная дата (.+)", "Row {0}: invalid date {1}.", "第 {0} 行：日期 {1} 无效。"),
    (r"Строка (\d+), ([^:]+): требуется конечное число",
     "Row {0}, {1}: enter a finite number.", "第 {0} 行，{1}：请输入有限数。"),
    (r"Строка (\d+), ([^:]+): некорректное число (.+) \(до 20 целых и 18 дробных разрядов\)",
     "Row {0}, {1}: invalid number {2}. Use up to 20 digits before and 18 after the decimal point.",
     "第 {0} 行，{1}：数字 {2} 无效。整数部分最多 20 位，小数部分最多 18 位。"),
    (r"Строка (\d+): время закрытия должно содержать часовой пояс",
     "Row {0}: closing time must include a time zone.", "第 {0} 行：平仓时间必须包含时区。"),
    (r"повторяющийся параметр (.+)", "duplicate parameter {0}", "参数 {0} 重复"),
    (r"параметр (.+) должен содержать JSON", "parameter {0} must contain JSON", "参数 {0} 必须包含 JSON 数据"),
    (r"неверный тип параметра (.+)", "invalid type for {0}", "{0} 的参数类型无效"),
    (r"Некорректная сумма портфеля: (.+)", "Invalid portfolio amount: {0}", "投资组合金额无效：{0}"),
    (r"Дата результата портфеля должна содержать часовой пояс: (.+)",
     "Portfolio date must include a time zone: {0}", "投资组合日期必须包含时区：{0}"),
    (r"Показатель портфеля не сходится с капиталом и потоками: (.+)",
     "Portfolio metric inconsistent with capital and cash flows: {0}", "投资组合指标与资金及出入金记录不符：{0}"),
    (r"Некорректный показатель портфеля: (.+)", "Invalid portfolio metric: {0}", "投资组合指标无效：{0}"),
    (r"Неверный формат даты: (.+)\. Используй dd\.mm\.yy или dd\.mm\.yyyy",
     "Invalid date: {0}. Use DD.MM.YY or DD.MM.YYYY.", "日期 {0} 无效。请使用 DD.MM.YY 或 DD.MM.YYYY 格式。"),
    (r"В app\.broker укажи auto или один из вариантов: (.+)\.",
     "Set app.broker to auto or one of: {0}.", "请将 app.broker 设为 auto 或以下选项之一：{0}。"),
    (r"Не найден токен (Finam|T-Bank)\. Укажи (.+) в окружении или \.env\.",
     "{0} token not found. Set {1} in the environment or .env.",
     "找不到 {0} 令牌。请在环境变量或 .env 中设置 {1}。"),
    (r"БКС: укажите refresh-токен для чтения в (.+) в окружении или \.env\.",
     "BCS: set {0} to your read-only refresh token in the environment or .env.",
     "BCS：请在环境变量或 .env 中将 {0} 设为只读刷新令牌。"),
    (r"БКС API: HTTP (\d+)\. Проверьте refresh-токен для чтения\.",
     "BCS API: HTTP {0}. Check your read-only refresh token.", "BCS API：HTTP {0}。请检查只读刷新令牌。"),
    (r"БКС API: HTTP (\d+)\.", "BCS API: HTTP {0}.", "BCS API：HTTP {0}。"),
    (r"БКС: некорректное числовое поле (.+)", "BCS: invalid numeric field {0}.", "BCS：数值字段 {0} 无效。"),
    (r"БКС: некорректный список (.+)", "BCS: invalid list {0}.", "BCS：列表 {0} 无效。"),
    (r"БКС: журнал поддерживает только целое положительное количество \((.+)\)\.",
     "BCS: quantity must be a positive integer ({0}).", "BCS：数量必须为正整数（{0}）。"),
    (r"Finam: неизвестная сторона (?:сделки|исполнения) (.+)", "Finam: unknown trade side for {0}.", "Finam：{0} 的交易方向未知。"),
    (r"Finam: количество (.+) должно быть положительным целым числом штук",
     "Finam: quantity for {0} must be a positive integer.", "Finam：{0} 的数量必须是正整数。"),
    (r"Finam: количество (.+) не является положительным целым числом штук",
     "Finam: quantity {0} is not a positive integer.", "Finam：数量 {0} 不是正整数。"),
    (r"Finam: отсутствует валюта исполнения или комиссии (.+)",
     "Finam: missing fill or commission currency for {0}.", "Finam：{0} 缺少成交或佣金币种。"),
    (r"Finam: инструмент отчёта (.+) нельзя однозначно сопоставить с историей исполнений",
     "Finam: no unique match for {0} in the fill history.", "Finam：无法在历史成交记录中唯一匹配 {0}。"),
    (r"Finam: для (.+) задай подтверждённый price_multipliers; денежная цена не определена",
     "Finam: price unknown. Set a verified price_multipliers value for {0}.",
     "Finam：无法确定价格。请为 {0} 设置已确认的 price_multipliers 值。"),
    (r"Finam: загрузка брокерского отчёта завершилась HTTP (\d+)",
     "Finam: report download failed with HTTP {0}.", "Finam：报表下载失败，HTTP 状态码 {0}。"),
    (r"Finam: неизвестный тип инструмента (.+)", "Finam: unknown instrument type for {0}.", "Finam：{0} 的品种类型未知。"),
    (r"Finam: метаданные не соответствуют (.+)", "Finam: metadata mismatch for {0}.", "Finam：元数据与 {0} 不匹配。"),
    (r"Finam: некорректная дата (.+)", "Finam: invalid date {0}.", "Finam：日期 {0} 无效。"),
    (r"Finam: дата без часового пояса (.+)", "Finam: date lacks a time zone: {0}", "Finam：日期缺少时区：{0}"),
    (r"Finam: некорректное число в (.+)", "Finam: invalid number in {0}.", "Finam：{0} 中的数值无效。"),
    (r"Finam: (.+) содержит НКД; расчёт P&L с НКД не поддерживается",
     "Finam: {0} includes accrued interest. P&L with accrued interest is unsupported.",
     "Finam：{0} 含有应计利息，暂不支持计算含应计利息的盈亏。"),
    (r"Портфель: некорректное время (.+)", "Portfolio: invalid time in {0}.", "投资组合：{0} 中的时间无效。"),
    (r"Портфель: некорректное число (.+)", "Portfolio: invalid number in {0}.", "投资组合：{0} 中的数值无效。"),
    (r"Портфель: отсутствует или некорректна валюта (.+)",
     "Portfolio: missing or invalid currency in {0}.", "投资组合：{0} 的币种缺失或无效。"),
    (r"Портфель: отсутствует (.+)", "Portfolio: missing {0}.", "投资组合：缺少 {0}。"),
    (r"Портфель: некорректный формат (.+)", "Portfolio: invalid format for {0}.", "投资组合：{0} 格式无效。"),
    (r"Портфель: противоречивый знак (.+)", "Portfolio: inconsistent sign for {0}.", "投资组合：{0} 的正负号不一致。"),
    (r"Портфель: API вернул некорректный список (.+)",
     "Portfolio: the API returned an invalid list for {0}.", "投资组合：API 返回的 {0} 列表无效。"),
)


# Only the final field in these wrappers is another application message.
_WRAPPERS = (
    (r"Операция (\d+): (.+)", "Transaction {0}: {1}", "第 {0} 笔交易：{1}"),
    (r"Ручное движение (\d+): (.+)", "Manual cash flow {0}: {1}", "第 {0} 条手动出入金记录：{1}"),
    (r"Не удалось прочитать (.+?\.(?i:xlsx|csv|tsv)): (.+)", "Could not read {0}: {1}", "无法读取 {0}：{1}"),
    (r"Некорректные параметры расчёта в (.+?\.(?i:xlsx)): (.+)", "Invalid calculation settings in {0}: {1}", "{0} 中的计算参数无效：{1}"),
)


def _translate(text: str, index: int) -> str:
    entry = _MESSAGES.get(text)
    if entry:
        return entry[index]
    if match := re.fullmatch(r"Не найден токен\. Укажи один из токенов в \.env: (.+)\.", text):
        variables = match[1]
        for source, name in _BROKERS.items():
            variables = variables.replace(f"({source})", f"({name})")
        return (f"No token found. Set one of these variables in .env: {variables}.",
                f"找不到令牌。请在 .env 中设置以下变量之一：{variables}。")[index]
    if match := re.fullmatch(r"Найдено несколько токенов\. Укажи (--broker \w+(?: или --broker \w+)+)\.", text):
        choices = match[1].replace(" или ", (" or ", " 或 ")[index])
        return (f"Multiple tokens found. Specify {choices}.", f"检测到多个令牌。请指定 {choices}。")[index]
    for pattern, en, zh in _PATTERNS:
        match = re.fullmatch(pattern, text)
        if match:
            return (en, zh)[index].format(*match.groups())
    return text


def translate_message(text: str, lang: str) -> str:
    """Localize known messages, preserving opaque API details and redaction markers."""
    if lang not in ("en", "zh-CN") or not text:
        return text
    index = 0 if lang == "en" else 1
    for pattern, en, zh in _WRAPPERS:
        match = re.fullmatch(pattern, text, re.DOTALL)
        if match:
            key, reason = match.groups()
            return (en, zh)[index].format(key, _translate(reason, index))
    return _translate(text, index)
