# 券商交易明细与分析报告

[Русский](README.md) · [English](README.en.md) · **简体中文**

可以从 Finam、T-Bank 或 BCS 导出交易记录，也可以直接分析本地 XLSX、CSV 或 TSV 文件。可查看手续费、各品种盈亏、未平仓头寸和累计交易盈亏。

在任一窗口的左上角可切换至 **简体中文**、**English** 或 **Русский**。应用会记住你的选择，新导出的 Excel 报表也会使用该语言。

## [下载 v6.2.0](https://github.com/Jeanorochka/moex-trade-diary/releases/tag/v6.2.0)

| 系统 | 安装方式 |
| --- | --- |
| [macOS 15+ · Apple Silicon](https://github.com/Jeanorochka/moex-trade-diary/releases/download/v6.2.0/BrokerReport-6.2.0-macOS-arm64.dmg) | 打开 DMG，将 BrokerReport 拖入“应用程序”。 |
| [macOS 14+ · Intel](https://github.com/Jeanorochka/moex-trade-diary/releases/download/v6.2.0/BrokerReport-6.2.0-macOS-x86_64.dmg) | 打开 DMG，将 BrokerReport 拖入“应用程序”。 |
| [Windows x64](https://github.com/Jeanorochka/moex-trade-diary/releases/download/v6.2.0/BrokerReport-6.2.0-Windows-x64.zip) | 解压 ZIP，双击 `BrokerReport.exe`。 |
| [Linux x86_64](https://github.com/Jeanorochka/moex-trade-diary/releases/download/v6.2.0/BrokerReport-6.2.0-Linux-x86_64.tar.gz) | 解压后运行 `./BrokerReport`。 |

[SHA-256 校验值](https://github.com/Jeanorochka/moex-trade-diary/releases/download/v6.2.0/SHA256SUMS) · [从源码构建](docs/BUILD.md)

Windows 版本未签名。Mac 版本采用本地签名，未经 Apple 公证。

## 离线体验

### Excel 报表示例（俄语）

**[下载 Excel 报表](https://github.com/Jeanorochka/moex-trade-diary/raw/refs/heads/main/docs/demo.xlsx)** · [用于重新分析的 JSON 文件](docs/demo.json)

示例包含 2026 年 3 月 2 日至 18 日的 12 笔模拟交易。初始资金为 250,000 卢布，期间没有入金或出金，期末已全部平仓。

在 BrokerReport 中重新分析时，请将 `demo.xlsx` 和 `demo.json` 放在同一文件夹中。

<details>
<summary>查看 Excel 报表（4 张截图）</summary>

![交易明细及盈利最高的五笔交易](docs/screenshots/01-trades.png)

![亏损交易、投资组合指标、最大回撤和风险价值（VaR）](docs/screenshots/02-portfolio.png)

![年化收益率、XIRR、各品种盈亏及手续费](docs/screenshots/03-returns.png)

![各品种盈亏柱状图](docs/screenshots/04-chart.png)

</details>

## 券商报表

点击齿轮图标添加券商令牌。BCS 需要只读刷新令牌。选择券商，加载账户，选择账户和日期范围，再核对初始资金与出入金记录。Mac 首次安装时的默认导出目录为 `~/BrokerReport/exports`。升级时会保留已有的报表目录。请将 JSON 和 Excel 报表保存在同一目录下，方便日后分析。

Mac 使用系统钥匙串保存令牌，Windows 使用 DPAPI。Linux 使用仅限文件所有者访问的本地文件，应用不会加密该文件。请勿公开令牌或含有账户信息的报表。
