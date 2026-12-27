# 券商交易明细与分析报告

[Русский](README.md) · [English](README.en.md) · **简体中文**

可以从 Finam、T-Bank 或 BCS 导出交易记录，也可以直接分析本地 XLSX、CSV 或 TSV 文件。桌面客户端采用俄语界面，可查看手续费、各品种盈亏、未平仓头寸和累计交易盈亏。

## [下载 v6.1.0](https://github.com/Jeanorochka/moex-trade-diary/releases/tag/v6.1.0)

| 系统 | 安装方式 |
| --- | --- |
| [macOS 15+ · Apple Silicon](https://github.com/Jeanorochka/moex-trade-diary/releases/download/v6.1.0/BrokerReport-6.1.0-macOS-arm64.dmg) | 打开 DMG，将 BrokerReport 拖入“应用程序”。 |
| [macOS 14+ · Intel](https://github.com/Jeanorochka/moex-trade-diary/releases/download/v6.1.0/BrokerReport-6.1.0-macOS-x86_64.dmg) | 打开 DMG，将 BrokerReport 拖入“应用程序”。 |
| [Windows x64](https://github.com/Jeanorochka/moex-trade-diary/releases/download/v6.1.0/BrokerReport-6.1.0-Windows-x64.zip) | 解压 ZIP，双击 `BrokerReport.exe`。 |
| [Linux x86_64](https://github.com/Jeanorochka/moex-trade-diary/releases/download/v6.1.0/BrokerReport-6.1.0-Linux-x86_64.tar.gz) | 解压后运行 `./BrokerReport`。 |

[SHA-256 校验值](https://github.com/Jeanorochka/moex-trade-diary/releases/download/v6.1.0/SHA256SUMS) · [从源码构建](docs/BUILD.md)

Windows 版本未签名。Mac 版本采用本地签名，未经 Apple 公证。

## 离线体验

### Excel 报表示例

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

<details>
<summary>含汇总的 CSV 示例和原始交易记录</summary>

[demo.csv](docs/demo.csv) 依次列出逐笔交易（`TRADE`）、各品种小计（`SUBTOTAL`）和总计（`TOTAL`）。`net_pnl` 表示扣除手续费后的盈亏，单位为卢布。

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

如需单独分析交易，请打开[原始 CSV 文件](docs/demo-trades.csv)并输入初始资金 250000 卢布。此文件不含投资组合估值及出入金记录。

![12 笔模拟交易的各品种盈亏](docs/analysis.png)

</details>

## 券商报表

点击齿轮图标添加券商令牌。BCS 需要只读刷新令牌。选择券商，加载账户，选择账户和日期范围，再核对初始资金与出入金记录。Mac 首次安装时的默认导出目录为 `~/BrokerReport/exports`。升级时会保留已有的报表目录。请将 JSON 和 Excel 报表保存在同一目录下，方便日后分析。

Mac 使用系统钥匙串保存令牌，Windows 使用 DPAPI。Linux 使用仅限文件所有者访问的本地文件，应用不会加密该文件。请勿公开令牌或含有账户信息的报表。
