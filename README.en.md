# Extended Brokerage Report

[Русский](README.md) · **English** · [简体中文](README.zh-CN.md)

Export trades from Finam, T-Bank or BCS, or open a local XLSX, CSV or TSV file. The Russian-language desktop app shows fees, results by instrument, open positions and cumulative trading results.

## [Download v6.1.0](https://github.com/Jeanorochka/moex-trade-diary/releases/tag/v6.1.0)

| Platform | Installation |
| --- | --- |
| [macOS 15+ · Apple Silicon](https://github.com/Jeanorochka/moex-trade-diary/releases/download/v6.1.0/BrokerReport-6.1.0-macOS-arm64.dmg) | Open the DMG and drag BrokerReport to Applications. |
| [macOS 14+ · Intel](https://github.com/Jeanorochka/moex-trade-diary/releases/download/v6.1.0/BrokerReport-6.1.0-macOS-x86_64.dmg) | Open the DMG and drag BrokerReport to Applications. |
| [Windows x64](https://github.com/Jeanorochka/moex-trade-diary/releases/download/v6.1.0/BrokerReport-6.1.0-Windows-x64.zip) | Extract the ZIP and open `BrokerReport.exe`. |
| [Linux x86_64](https://github.com/Jeanorochka/moex-trade-diary/releases/download/v6.1.0/BrokerReport-6.1.0-Linux-x86_64.tar.gz) | Extract the archive and run `./BrokerReport`. |

[SHA-256 checksums](https://github.com/Jeanorochka/moex-trade-diary/releases/download/v6.1.0/SHA256SUMS) · [Build from source](docs/BUILD.md)

Windows builds are unsigned. The Mac app is signed ad hoc and has no Apple notarization.

## Try it offline

### Sample Excel report

**[Download the Excel report](https://github.com/Jeanorochka/moex-trade-diary/raw/refs/heads/main/docs/demo.xlsx)** · [JSON for reopening the report](docs/demo.json)

BrokerReport exported this workbook from 12 simulated trades on 2–18 March 2026. The account started with ₽250,000, had no deposits or withdrawals and ended with all positions closed.

Page two shows the 17-day return, its annualized equivalent and XIRR. The annualized rate extrapolates the short sample. Drawdown and VaR are estimates based on trading results.

![Page two of the exported workbook with portfolio metrics, annualized returns and results by instrument](docs/demo-portfolio.png)

Excel only needs the XLSX file. To reopen the report in BrokerReport, save `demo.xlsx` and `demo.json` in the same folder. Select **Пропустить** (Skip) → **Аналитика файла** (File analysis), open `demo.xlsx` and click **Рассчитать аналитику** (Analyze).

<details>
<summary>CSV with subtotals and source trades</summary>

[demo.csv](docs/demo.csv) contains individual trades (`TRADE`), totals by ticker (`SUBTOTAL`) and a grand total (`TOTAL`). The `net_pnl` column shows the result after fees in rubles.

```csv
type,date,ticker,entry_price,exit_price,gross_pnl,commission,net_pnl,trades,wins,losses,win_rate
TRADE,2026-03-02,SBER,300,306,1200,24,1176,,,,
TRADE,2026-03-03,MOEX,185,188,600,15,585,,,,
TRADE,2026-03-04,LKOH,5900,5840,-600,22,-622,,,,
TRADE,2026-03-05,GAZP,130,128,-400,14,-414,,,,
TRADE,2026-03-06,YDEX,4400,4470,1400,28,1372,,,,
TRADE,2026-03-10,SBER,306,303,-300,16,-316,,,,
TRADE,2026-03-11,ROSN,420,427,700,17,683,,,,
TRADE,2026-03-12,MOEX,188,192,800,16,784,,,,
TRADE,2026-03-13,LKOH,5840,5910,700,19,681,,,,
TRADE,2026-03-16,YDEX,4470,4500,600,20,580,,,,
TRADE,2026-03-17,GAZP,128,127,-200,12,-212,,,,
TRADE,2026-03-18,ROSN,427,432,500,18,482,,,,
SUBTOTAL,,YDEX,,,2000,48,1952,2,2,0,100.00%
SUBTOTAL,,MOEX,,,1400,31,1369,2,2,0,100.00%
SUBTOTAL,,ROSN,,,1200,35,1165,2,2,0,100.00%
SUBTOTAL,,SBER,,,900,40,860,2,1,1,50.00%
SUBTOTAL,,LKOH,,,100,41,59,2,1,1,50.00%
SUBTOTAL,,GAZP,,,-600,26,-626,2,0,2,0.00%
TOTAL,,,,,5000,221,4779,12,8,4,66.67%
```

To analyze trades alone, open the [source CSV](docs/demo-trades.csv) and enter 250000 as starting capital. This input contains no account valuations or cash flow history.

![Trade results by instrument for 12 sample trades](docs/analysis.png)

</details>

## Broker reports

Use the gear to add a broker token. BCS requires a read-only refresh token. Select a broker, load accounts, choose an account and dates, then review starting capital and cash flows. New macOS installations use `~/BrokerReport/exports`. Existing report folders are preserved on upgrade. Keep the JSON beside the Excel report for later analysis.

The app stores tokens in macOS Keychain, with Windows DPAPI or in an owner-only file on Linux. The Linux file is unencrypted. Keep tokens and exported account data private.
