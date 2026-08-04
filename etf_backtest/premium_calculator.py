"""折溢价计算与套利信号

LOF / ETF 二级市场交易价 vs IOPV（基金份额参考净值）的偏离：
- 溢价率 = (市场价 - IOPV) / IOPV
- 折价 = 负溢价率

常见策略：
- 高折价套利：折价 > 1% 时买入博回归
- 高溢价套利：溢价 > 2% 时卖出博回归
"""
from __future__ import annotations
from dataclasses import dataclass
from typing import List, Optional


@dataclass
class PremiumSignal:
    """单日折溢价信号"""
    date: str
    symbol: str
    market_price: float
    iopv: float
    premium_pct: float  # 百分比

    def is_arb_opportunity(self, buy_threshold: float = 0.01, sell_threshold: float = 0.02) -> Optional[str]:
        """是否套利机会 + 方向

        Args:
            buy_threshold: 折价超过此值买入（默认 1%）
            sell_threshold: 溢价超过此值卖出（默认 2%）

        Returns:
            None / "buy" / "sell"
        """
        if self.premium_pct <= -buy_threshold:
            return "buy"  # 折价买入博回归
        if self.premium_pct >= sell_threshold:
            return "sell"  # 溢价卖出博回归
        return None


def calculate_premium(market_price: float, iopv: float) -> float:
    """计算折溢价率（百分比）

    正数 = 溢价（市价 > 净值）
    负数 = 折价（市价 < 净值）
    """
    if iopv <= 0:
        return 0.0
    return (market_price - iopv) / iopv


def scan_for_arb(
    data: List[dict],
    buy_threshold: float = 0.01,
    sell_threshold: float = 0.02,
) -> List[PremiumSignal]:
    """扫描一组 {date, symbol, market_price, iopv} 数据，返回套利机会

    Args:
        data: 每项至少包含 date, symbol, market_price, iopv
        buy_threshold: 折价买入阈值
        sell_threshold: 溢价卖出阈值

    Returns:
        PremiumSignal 列表
    """
    signals: List[PremiumSignal] = []
    for row in data:
        premium = calculate_premium(row["market_price"], row["iopv"])
        signal = PremiumSignal(
            date=row["date"],
            symbol=row["symbol"],
            market_price=row["market_price"],
            iopv=row["iopv"],
            premium_pct=premium,
        )
        if signal.is_arb_opportunity(buy_threshold, sell_threshold):
            signals.append(signal)
    return signals


if __name__ == "__main__":
    # 演示：mock 3 天数据，扫描套利机会
    mock_data = [
        {"date": "2026-08-01", "symbol": "161725", "market_price": 1.20, "iopv": 1.205},  # -0.4% 折价
        {"date": "2026-08-01", "symbol": "163406", "market_price": 1.50, "iopv": 1.475},  # +1.7% 溢价
        {"date": "2026-08-02", "symbol": "161725", "market_price": 1.18, "iopv": 1.205},  # -2.1% 折价（套利）
        {"date": "2026-08-02", "symbol": "163406", "market_price": 1.55, "iopv": 1.475},  # +5.1% 溢价（套利）
    ]
    opps = scan_for_arb(mock_data)
    print(f"发现 {len(opps)} 个套利机会：")
    for o in opps:
        action = "BUY" if o.premium_pct < 0 else "SELL"
        print(f"  {action} {o.symbol} @ {o.market_price:.3f} (IOPV={o.iopv:.3f}, {o.premium_pct:+.2%})")