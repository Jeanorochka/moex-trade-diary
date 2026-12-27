# TradeDiary · 莫斯科交易所交易日记

[Русский](README.md) · [English](README.en.md) · **简体中文**

可以从 Finam、T-Bank 或 BCS 导出交易记录，也可以直接分析本地 XLSX、CSV 或 TSV 文件。桌面客户端采用俄语界面，可查看手续费、各品种盈亏、未平仓头寸和累计交易盈亏。

## [下载 v6.1.0](https://github.com/Jeanorochka/moex-trade-diary/releases/tag/v6.1.0)

| 系统 | 安装方式 |
| --- | --- |
| [macOS 15+ · Apple Silicon](https://github.com/Jeanorochka/moex-trade-diary/releases/download/v6.1.0/TradeDiary-6.1.0-macOS-arm64.dmg) | 打开 DMG，将 TradeDiary 拖入“应用程序”。 |
| [macOS 14+ · Intel](https://github.com/Jeanorochka/moex-trade-diary/releases/download/v6.1.0/TradeDiary-6.1.0-macOS-x86_64.dmg) | 打开 DMG，将 TradeDiary 拖入“应用程序”。 |
| [Windows x64](https://github.com/Jeanorochka/moex-trade-diary/releases/download/v6.1.0/TradeDiary-6.1.0-Windows-x64.zip) | 解压 ZIP，双击 `TradeDiary.exe`。 |
| [Linux x86_64](https://github.com/Jeanorochka/moex-trade-diary/releases/download/v6.1.0/TradeDiary-6.1.0-Linux-x86_64.tar.gz) | 解压后运行 `./TradeDiary`。 |

[SHA-256 校验值](https://github.com/Jeanorochka/moex-trade-diary/releases/download/v6.1.0/SHA256SUMS) · [从源码构建](docs/BUILD.md)

Windows 版本未签名。Mac 版本采用本地签名，未经 Apple 公证。

## 离线体验

点击 **Пропустить**（跳过）→ **Аналитика файла**（文件分析），选择 [demo.csv](docs/demo.csv)，输入初始资金 250000，然后点击 **Рассчитать аналитику**（开始分析）。

![12 笔模拟交易的各品种盈亏](docs/analysis.png)

## 券商报表

点击齿轮图标添加券商令牌。BCS 需要只读刷新令牌。选择券商，加载账户，选择账户和日期范围，再核对初始资金与出入金记录。Mac 默认导出目录为 `~/TradeDiary/exports`。请将 JSON 和 Excel 报表保存在同一目录下，方便日后分析。

Mac 使用系统钥匙串保存令牌，Windows 使用 DPAPI。Linux 使用仅限文件所有者访问的本地文件，应用不会加密该文件。请勿公开令牌或含有账户信息的报表。
