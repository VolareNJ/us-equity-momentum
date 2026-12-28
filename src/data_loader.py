"""读取本地 SPY 日线。只有显式刷新才会访问网络。"""

import csv
import io
from datetime import date
from math import isfinite
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
HISTORY = ROOT / "data/raw/SPY.csv"
SAMPLE = ROOT / "data/sample/SPY.csv"
OUTPUT = ROOT / "data/processed/SPY_returns.csv"
START = "2015-01-01"
END = "2026-12-28"  # 右端点不含当天，便于复现这次练习
FIELDS = ("Open", "High", "Low", "Close", "Adj Close", "Volume", "Dividends")


def parse_quotes(text):
    """检查必需列、空值、价格和日期顺序。遇到异常就指出位置。"""
    reader = csv.DictReader(io.StringIO(text))
    missing = {"Date", *FIELDS}.difference(reader.fieldnames or [])
    if missing:
        raise ValueError("缺少列 " + ", ".join(sorted(missing)))
    rows = []
    for line, raw in enumerate(reader, 2):
        try:
            day = date.fromisoformat(raw["Date"])
        except (TypeError, ValueError) as exc:
            raise ValueError(f"第 {line} 行日期缺失或格式错误") from exc
        if rows and day <= rows[-1]["Date"]:
            raise ValueError(f"{day} 日期重复或未按升序排列")
        row = {"Date": day}
        for key in FIELDS:
            try:
                value = float(raw[key])
            except (TypeError, ValueError) as exc:
                raise ValueError(f"{day} 的 {key} 缺失或格式错误") from exc
            if not isfinite(value) or value < 0 or (key not in ("Dividends", "Volume") and value == 0):
                raise ValueError(f"{day} 的 {key} 数值无效")
            row[key] = value
        rows.append(row)
    if len(rows) < 2:
        raise ValueError("至少需要两条有效日线。")
    return rows


def download_csv():
    try:
        import yfinance as yf
    except ImportError as exc:
        raise RuntimeError("请按 README 安装下载依赖，或先去掉 --download 离线运行。") from exc
    try:
        frame = yf.Ticker("SPY").history(
            start=START, end=END, interval="1d", auto_adjust=False,
            actions=True, keepna=True, timeout=20,
        )
    except Exception as exc:
        raise RuntimeError(f"SPY 下载失败，原文件未改动。{exc}") from exc
    if frame.empty:
        raise RuntimeError("没有取到 SPY 行情，原文件未改动。请稍后重试。")
    return frame.to_csv(index_label="Date", date_format="%Y-%m-%d", lineterminator="\n")


def save_text(path, text):
    path.parent.mkdir(parents=True, exist_ok=True)
    temporary = path.with_suffix(".csv.tmp")
    temporary.write_text(text, encoding="utf-8", newline="")
    temporary.replace(path)


def load_quotes(refresh=False):
    if refresh:
        text = download_csv()
        rows = parse_quotes(text)
        if HISTORY.exists():
            old = parse_quotes(HISTORY.read_text(encoding="utf-8-sig"))
            if not {r["Date"] for r in old}.issubset(r["Date"] for r in rows):
                raise ValueError("新下载缺少已有日期，保留原行情文件。")
        save_text(HISTORY, text)
        return HISTORY, rows
    path = HISTORY if HISTORY.exists() else SAMPLE
    return path, parse_quotes(path.read_text(encoding="utf-8-sig"))


def save_returns(rows, price_returns, adjusted_returns, path=OUTPUT):
    data = io.StringIO()
    writer = csv.writer(data, lineterminator="\n")
    writer.writerow(["Date", "Close", "Adj Close", "Dividends", "price_return", "adjusted_return"])
    for row, price, adjusted in zip(rows, price_returns, adjusted_returns, strict=True):
        writer.writerow([row["Date"], row["Close"], row["Adj Close"], row["Dividends"], price, adjusted])
    save_text(path, data.getvalue())
