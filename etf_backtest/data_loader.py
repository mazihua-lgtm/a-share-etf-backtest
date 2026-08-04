"""Mock 数据加载器（akshare / ETFirst 适配器）

生产环境可替换为真实 akshare.ak.fund_etf_hist_em() 调用，
但本仓库以 mock 演示为主，避免环境依赖。
"""
from __future__ import annotations
import json
import random
from datetime import datetime, timedelta
from pathlib import Path
from typing import List, Dict, Any


class ETFBar:
    """单根 K 线（OHLCV）"""
    def __init__(self, date: str, open_: float, high: float, low: float, close: float, volume: float):
        self.date = date
        self.open = open_
        self.high = high
        self.low = low
        self.close = close
        self.volume = volume

    def to_dict(self) -> Dict[str, Any]:
        return {
            "date": self.date,
            "open": self.open,
            "high": self.high,
            "low": self.low,
            "close": self.close,
            "volume": self.volume,
        }


def load_mock_etf_data(
    symbol: str = "510300",
    days: int = 252,
    start_price: float = 4.0,
    volatility: float = 0.015,
    seed: int = 42,
) -> List[ETFBar]:
    """生成 mock ETF 历史数据（带趋势和噪声）

    Args:
        symbol: ETF 代码（仅用于标识）
        days: 生成多少根 K 线
        start_price: 起始价格
        volatility: 日波动率
        seed: 随机种子（保证可重复）

    Returns:
        ETFBar 列表
    """
    random.seed(seed)
    bars: List[ETFBar] = []
    price = start_price
    base_date = datetime.now() - timedelta(days=days)

    for i in range(days):
        date = (base_date + timedelta(days=i)).strftime("%Y-%m-%d")
        # 模拟趋势：每 60 天切换一次方向
        drift = 0.0005 if (i // 60) % 2 == 0 else -0.0003
        shock = random.gauss(0, volatility)
        close = max(0.1, price * (1 + drift + shock))
        open_ = price
        high = max(open_, close) * (1 + abs(random.gauss(0, volatility / 2)))
        low = min(open_, close) * (1 - abs(random.gauss(0, volatility / 2)))
        volume = random.uniform(1e6, 5e7)
        bars.append(ETFBar(date, open_, high, low, close, volume))
        price = close

    return bars


def load_iopv_mock(symbol: str, date: str) -> float:
    """Mock IOPV（基金份额参考净值）"""
    random.seed(hash(symbol + date) % (2**32))
    return round(random.uniform(1.0, 1.5), 4)


if __name__ == "__main__":
    # 演示：生成 252 天 mock 数据，输出前 5 根
    bars = load_mock_etf_data("510300", days=252)
    print(f"生成 {len(bars)} 根 K 线")
    print("前 5 根：")
    for bar in bars[:5]:
        print(json.dumps(bar.to_dict(), ensure_ascii=False))