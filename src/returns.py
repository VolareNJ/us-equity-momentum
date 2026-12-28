"""第一课只需要读这个文件。收益率用小数表示，0.1 代表 10%。"""

from math import isfinite


def daily_returns(prices):
    """传入按时间排列的价格。首日没有前一日价格，用 None 占位。"""
    if not prices:
        return []
    if any(not isfinite(p) or p <= 0 for p in prices):
        raise ValueError("价格必须是大于 0 的有限数。")

    result = [None]
    for i in range(1, len(prices)):
        yesterday = prices[i - 1]
        today = prices[i]
        result.append(today / yesterday - 1)
    return result


def cumulative_return(returns):
    """把初始资金看作 1，每一天按当日收益率更新资金。"""
    wealth = 1.0
    for i, r in enumerate(returns):
        if i == 0 and r is None:
            continue
        wealth *= 1 + r
    return wealth - 1
