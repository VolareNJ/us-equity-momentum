"""Project 001 · 第一次运行只需 python3 start.py"""

import argparse

from src.data_loader import FIELDS, OUTPUT, ROOT, load_quotes, save_returns
from src.returns import cumulative_return, daily_returns

# 第一个小实验：把最后的 99 改成 100，先算出你的答案再运行。
PRICES = [100, 110, 99]


def warmup():
    changes = daily_returns(PRICES)
    print("01  三个价格")
    print("价格   ", " → ".join(map(str, PRICES)))
    print("日收益 ", " → ".join("空" if r is None else f"{r:+.2%}" for r in changes))
    print(f"累计   {cumulative_return(changes):+.2%}")


def study_spy(refresh):
    path, rows = load_quotes(refresh)
    price = daily_returns([r["Close"] for r in rows])
    adjusted = daily_returns([r["Adj Close"] for r in rows])
    save_returns(rows, price, adjusted)

    print("\n02  SPY 日线")
    print(f"输入   {path.relative_to(ROOT)}")
    print(f"区间   {rows[0]['Date']} 至 {rows[-1]['Date']}，共 {len(rows):,} 行")
    print("字段   Date, " + ", ".join(FIELDS))
    print(f"检查   必需字段无缺失，日期严格递增，生成 {len(rows) - 1:,} 个日收益率")
    for i, row in enumerate(rows):
        if i > 0 and row["Date"].isoformat() == "2025-03-21":
            print(f"观察   {row['Date']}  收盘价 {rows[i-1]['Close']:.2f} → {row['Close']:.2f} 美元"
                  f"，每份分红 {row['Dividends']:.3f} 美元")
            print(f"       价格收益率 {price[i]:+.4%}    复权收益率 {adjusted[i]:+.4%}")
            break
    print(f"输出   {OUTPUT.relative_to(ROOT)}（第一行收益率留空）")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Project 001 · SPY 每日收益率")
    parser.add_argument("--download", action="store_true", help="联网重新下载 SPY，默认读本地 CSV")
    args = parser.parse_args()
    try:
        warmup()
        study_spy(args.download)
    except (ValueError, OSError, RuntimeError) as error:
        parser.exit(1, f"未完成 · {error}\n")
