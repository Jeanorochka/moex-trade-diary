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

点击 **Пропустить**（跳过）→ **Аналитика файла**（文件分析），选择 [demo.csv](docs/demo.csv)，输入初始资金 250000，然后点击 **Рассчитать аналитику**（开始分析）。

### CSV 示例

每行代表一笔交易。`gross_pnl` 表示该笔交易扣除手续费前的盈亏，`commission` 表示手续费，单位为卢布。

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

### CSV 交易汇总

2026 年 3 月 2 日至 18 日共 12 笔交易，其中 8 笔盈利（66.67%），4 笔亏损。扣除手续费后净利润为 **4,779 ₽**，占初始资金 250,000 ₽ 的 **1.91%**。

| 代码 | 交易笔数 | 扣费前盈亏 | 手续费 | 已平仓 | 未平仓 | 净盈亏 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| GAZP | 2 | −600 | 26 | −626 | 0 | −626 |
| LKOH | 2 | 100 | 41 | +59 | 0 | +59 |
| SBER | 2 | 900 | 40 | +860 | 0 | +860 |
| ROSN | 2 | 1,200 | 35 | +1,165 | 0 | +1,165 |
| MOEX | 2 | 1,400 | 31 | +1,369 | 0 | +1,369 |
| YDEX | 2 | 2,000 | 48 | +1,952 | 0 | +1,952 |
| **合计** | **12** | **5,000** | **221** | **+4,779** | **0** | **+4,779** |

金额单位为卢布。已平仓、未平仓及净盈亏均已扣除手续费。 [CSV 汇总表](docs/demo-summary.csv)

![12 笔模拟交易的各品种盈亏](docs/analysis.png)

## 券商报表

点击齿轮图标添加券商令牌。BCS 需要只读刷新令牌。选择券商，加载账户，选择账户和日期范围，再核对初始资金与出入金记录。Mac 首次安装时的默认导出目录为 `~/BrokerReport/exports`。升级时会保留已有的报表目录。请将 JSON 和 Excel 报表保存在同一目录下，方便日后分析。

Mac 使用系统钥匙串保存令牌，Windows 使用 DPAPI。Linux 使用仅限文件所有者访问的本地文件，应用不会加密该文件。请勿公开令牌或含有账户信息的报表。
