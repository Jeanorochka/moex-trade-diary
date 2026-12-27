# TradeDiary · MOEX trade journal

[Русский](README.md) · **English** · [简体中文](README.zh-CN.md)

Export trades from Finam, T-Bank or BCS, or open a local XLSX, CSV or TSV file. The Russian-language desktop app shows fees, results by instrument, open positions and cumulative trading results.

## [Download v6.1.0](https://github.com/Jeanorochka/moex-trade-diary/releases/tag/v6.1.0)

| Platform | Installation |
| --- | --- |
| [macOS 15+ · Apple Silicon](https://github.com/Jeanorochka/moex-trade-diary/releases/download/v6.1.0/TradeDiary-6.1.0-macOS-arm64.dmg) | Open the DMG and drag TradeDiary to Applications. |
| [macOS 14+ · Intel](https://github.com/Jeanorochka/moex-trade-diary/releases/download/v6.1.0/TradeDiary-6.1.0-macOS-x86_64.dmg) | Open the DMG and drag TradeDiary to Applications. |
| [Windows x64](https://github.com/Jeanorochka/moex-trade-diary/releases/download/v6.1.0/TradeDiary-6.1.0-Windows-x64.zip) | Extract the ZIP and open `TradeDiary.exe`. |
| [Linux x86_64](https://github.com/Jeanorochka/moex-trade-diary/releases/download/v6.1.0/TradeDiary-6.1.0-Linux-x86_64.tar.gz) | Extract the archive and run `./TradeDiary`. |

[SHA-256 checksums](https://github.com/Jeanorochka/moex-trade-diary/releases/download/v6.1.0/SHA256SUMS) · [Build from source](docs/BUILD.md)

Windows builds are unsigned. The Mac app is signed ad hoc and has no Apple notarization.

## Try it offline

Choose **Пропустить** (Skip) → **Аналитика файла** (File analysis). Open [demo.csv](docs/demo.csv), enter 250000 as starting capital and click **Рассчитать аналитику** (Analyze).

![Trade results by instrument for 12 sample trades](docs/analysis.png)

## Broker reports

Use the gear to add a broker token. BCS requires a read-only refresh token. Select a broker, load accounts, choose an account and dates, then review starting capital and cash flows. On macOS, exports default to `~/TradeDiary/exports`. Keep the JSON beside the Excel report for later analysis.

The app stores tokens in macOS Keychain, with Windows DPAPI or in an owner-only file on Linux. The Linux file is unencrypted. Keep tokens and exported account data private.
