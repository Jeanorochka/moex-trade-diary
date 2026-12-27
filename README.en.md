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

Choose **Пропустить** (Skip) → **Аналитика файла** (File analysis). Open [demo.csv](docs/demo.csv), enter 250000 as starting capital and click **Рассчитать аналитику** (Analyze).

### Sample CSV

Each row represents one trade. `gross_pnl` is the full trade result before fees. `commission` is the fee in rubles.

```csv
date,ticker,entry_price,exit_price,gross_pnl,commission
2026-03-02,SBER,300,306,1200,24
2026-03-03,MOEX,185,188,600,15
2026-03-04,LKOH,5900,5840,-600,22
2026-03-05,GAZP,130,128,-400,14
2026-03-06,YDEX,4400,4470,1400,28
2026-03-10,SBER,306,303,-300,16
2026-03-11,ROSN,420,427,700,17
2026-03-12,MOEX,188,192,800,16
2026-03-13,LKOH,5840,5910,700,19
2026-03-16,YDEX,4470,4500,600,20
2026-03-17,GAZP,128,127,-200,12
2026-03-18,ROSN,427,432,500,18
```

### CSV summary

Of the 12 trades on 2–18 March 2026, 8 were profitable (66.67%) and 4 lost money. Net profit was **₽4,779**, or **1.91%** of the initial ₽250,000.

| Ticker | Trades | Gross | Fees | Closed | Open | Net |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| GAZP | 2 | −600 | 26 | −626 | 0 | −626 |
| LKOH | 2 | 100 | 41 | +59 | 0 | +59 |
| SBER | 2 | 900 | 40 | +860 | 0 | +860 |
| ROSN | 2 | 1,200 | 35 | +1,165 | 0 | +1,165 |
| MOEX | 2 | 1,400 | 31 | +1,369 | 0 | +1,369 |
| YDEX | 2 | 2,000 | 48 | +1,952 | 0 | +1,952 |
| **Total** | **12** | **5,000** | **221** | **+4,779** | **0** | **+4,779** |

All amounts are in rubles. Closed, open and net results already include fees. [Summary CSV](docs/demo-summary.csv)

![Trade results by instrument for 12 sample trades](docs/analysis.png)

## Broker reports

Use the gear to add a broker token. BCS requires a read-only refresh token. Select a broker, load accounts, choose an account and dates, then review starting capital and cash flows. New macOS installations use `~/BrokerReport/exports`. Existing report folders are preserved on upgrade. Keep the JSON beside the Excel report for later analysis.

The app stores tokens in macOS Keychain, with Windows DPAPI or in an owner-only file on Linux. The Linux file is unencrypted. Keep tokens and exported account data private.
