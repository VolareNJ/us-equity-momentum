# Project 001 · US Equity Momentum

**Milestone 001　从价格算出 SPY 的每日收益率**

解压后把整个 `us-equity-momentum` 文件夹放在自己的项目目录，例如 `~/Projects/`。项目的代码、说明和数据都在这个文件夹里，不依赖 `~/.codex`。这是按先前约定重建的版本，Git 从本次重建开始记录。

## 先做一个 5 分钟实验

在项目根目录打开终端。使用 Python 3.10 或更高版本，首次运行无需联网或安装第三方包。

```bash
python3 start.py
```

Windows 可以用 `py -3 start.py`。如果你的 Python 命令是 `python`，就用 `python start.py`。

1. 先看前三个价格 `100 → 110 → 99`。第一次涨了 10 元，第二次跌了 11 元。两次涨跌幅的绝对值都是 10%，累计却亏了 1%。
2. 打开 [start.py](start.py)，把 `PRICES = [100, 110, 99]` 里的 `99` 改成 `100`。运行前，先写下你猜测的最后一天收益率和累计收益率。
3. 再运行一次。读 [src/returns.py](src/returns.py) 里的 `daily_returns`，用一句话解释最后一天应该用哪个价格作分母。这就完成了今天的练习。

改动只影响手算示例。SPY 的数据保持独立。可以用 `git diff` 查看自己的改动。

## 用真实行情检查同一个公式

程序会读本地 CSV，检查必需字段、空值和日期顺序，计算两种日收益率。检查结果出现在终端，逐日明细保存在 [data/processed/SPY_returns.csv](data/processed/SPY_returns.csv)。

| 列 | 计算方法 | 阅读提示 |
| --- | --- | --- |
| `price_return` | 今日 Close ÷ 上个交易日 Close − 1 | 衡量收盘价变动 |
| `adjusted_return` | 今日 Adj Close ÷ 上个交易日 Adj Close − 1 | 使用数据提供方的复权口径，已反映分红等调整 |
| `Dividends` | 行情源给出的每份现金分红（美元） | 用来核对分红日。不要再把分红加进复权收益率 |

CSV 中 0.01 表示 1%。首行缺少前一交易日价格，两列收益率都留空。累计收益率用每日的 `1 + r` 连乘，再减 1。

试着找出 **2025-03-21** 这行。前收盘价约 565.49 美元，当日收盘价约 563.98 美元，分红 1.696 美元。只看价格，当日约为 −0.267%。把分红计入，手算 `(563.98 + 1.696) / 565.49 - 1` 约为 +0.033%。手算只用作核对方向和量级，原始精度和复权算法会影响末位。

## 行情来源与复现

- [Yahoo Finance · SPY 历史数据](https://finance.yahoo.com/quote/SPY/history/) 通过 [yfinance](https://ranaroussi.github.io/yfinance/reference/yfinance.price_history.html) 获取。日线保留交易所当地日期，设定 `auto_adjust=False` 同时取得 Close 与 Adj Close。
- 本次请求从 2015-01-01 开始，截至 2026-12-28 当天之前。随包的 [SPY.csv](data/raw/SPY.csv) 实际覆盖 2015-01-02 至 2026-12-24，共 3,013 条日线，每种口径各 3,012 条有效收益率。
- 打包前已逐日核对 XNYS 交易日历，并用 pandas 的 `pct_change(fill_method=None)` 复算两列。日常运行只检查文件内的记录。程序不会自动填补缺失的交易日。
- Git 跟踪代码、文档、测试和 9 行练习样本。完整行情和计算结果随 ZIP 提供，默认不进 Git。单独克隆 Git 后如果缺少完整行情，程序会读取 [练习样本](data/sample/SPY.csv)，终端会显示实际路径和行数。
- 阅读顺序建议先看 [收益率公式](src/returns.py)，再看 [运行入口](start.py)，最后看 [行情读写](src/data_loader.py)。

### 可选操作

离线测试可在项目根目录运行。

```bash
python3 -m unittest discover -s tests -v
```

需要亲自下载时，再执行下面三条命令。成功后会更新本地行情和计算结果。数据源可能修订复权价，要对照不同批次请保留原压缩包。日期范围由 [data_loader.py](src/data_loader.py) 中的 START 和 END 决定。

**macOS / Linux**

```bash
python3 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
.venv/bin/python start.py --download
```

**Windows PowerShell**

```powershell
py -3 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe start.py --download
```

## 下次从这里继续

项目长期目标是研究美股 12–1 动量选股、月度等权调仓和 SPY 基准比较。目前只完成了 SPY 数据与收益率的参考实现。学习者的第一步是改动三个价格、核对计算，然后解释分红日两种收益率的差异。下一次可以直接带上运行输出和自己的解释继续，不需要先扩展股票池。
