# Extended Brokerage Report

[Русский](README.md) · **English** · [简体中文](README.zh-CN.md)

Export trades from Finam, T-Bank or BCS, or open a local XLSX, CSV or TSV file. The app shows fees, results by instrument, open positions and cumulative trading results.

Choose **English**, **简体中文** or **Русский** in the top left of any window. The app remembers your choice and uses it for new Excel reports.

## [Download v6.2.0](https://github.com/Jeanorochka/moex-trade-diary/releases/tag/v6.2.0)

| Platform | Installation |
| --- | --- |
| [macOS 15+ · Apple Silicon](https://github.com/Jeanorochka/moex-trade-diary/releases/download/v6.2.0/BrokerReport-6.2.0-macOS-arm64.dmg) | Open the DMG and drag BrokerReport to Applications. |
| [macOS 14+ · Intel](https://github.com/Jeanorochka/moex-trade-diary/releases/download/v6.2.0/BrokerReport-6.2.0-macOS-x86_64.dmg) | Open the DMG and drag BrokerReport to Applications. |
| [Windows x64](https://github.com/Jeanorochka/moex-trade-diary/releases/download/v6.2.0/BrokerReport-6.2.0-Windows-x64.zip) | Extract the ZIP and open `BrokerReport.exe`. |
| [Linux x86_64](https://github.com/Jeanorochka/moex-trade-diary/releases/download/v6.2.0/BrokerReport-6.2.0-Linux-x86_64.tar.gz) | Extract the archive and run `./BrokerReport`. |

[SHA-256 checksums](https://github.com/Jeanorochka/moex-trade-diary/releases/download/v6.2.0/SHA256SUMS) · [Build from source](docs/BUILD.md)

Windows builds are unsigned. The Mac app is signed ad hoc and has no Apple notarization.

## Try it offline

### Sample Excel report in Russian

**[Download the Excel report](https://github.com/Jeanorochka/moex-trade-diary/raw/refs/heads/main/docs/demo.xlsx)** · [JSON for reopening the report](docs/demo.json)

The example covers 12 simulated trades from 2 to 18 March 2026. Starting capital was ₽250,000. There were no deposits or withdrawals, and all positions were closed.

To reopen the report in BrokerReport, keep `demo.xlsx` and `demo.json` in the same folder.

<details>
<summary>View the Excel report · 4 screenshots</summary>

![Trade history and the five most profitable trades](docs/screenshots/01-trades.png)

![Losing trades, portfolio metrics, drawdown and VaR](docs/screenshots/02-portfolio.png)

![Annualized return, XIRR, results by instrument and fees](docs/screenshots/03-returns.png)

![Bar chart of results by instrument](docs/screenshots/04-chart.png)

</details>

## Broker reports

Use the gear to add a broker token. BCS requires a read-only refresh token. Select a broker, load accounts, choose an account and dates, then review starting capital and cash flows. New macOS installations use `~/BrokerReport/exports`. Existing report folders are preserved on upgrade. Keep the JSON beside the Excel report for later analysis.

The app stores tokens in macOS Keychain, with Windows DPAPI or in an owner-only file on Linux. The Linux file is unencrypted. Keep tokens and exported account data private.
