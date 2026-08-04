"""均值回归策略 — 价格偏离均值后回归

策略：
- 计算 N 日均线作为均值
- 价格偏离均值 > 阈值时反向开仓
- 价格回归均值附近时平仓
"""
from __future__ import annotations
from typing import List
from .strategy_base import Strategy, Signal
from .data_loader import ETFBar


class MeanReversionStrategy(Strategy):
    """均值回归策略"""

    def __init__(
        self,
        name: str = "mean_reversion_default",
        lookback: int = 20,
        entry_threshold: float = 0.03,  # 偏离 3% 开仓
        exit_threshold: float = 0.005,   # 回归 0.5% 平仓
    ):
        super().__init__(name)
        self.lookback = lookback
        self.entry_threshold = entry_threshold
        self.exit_threshold = exit_threshold

    def generate_signals(self, bars: List[ETFBar]) -> List[Signal]:
        if len(bars) < self.lookback + 1:
            return []

        signals: List[Signal] = []
        position: str = "flat"  # "long" / "short" / "flat"
        # 简化：A 股 ETF 不能做空，仅做多偏离后回归

        for i in range(self.lookback, len(bars)):
            recent = bars[i - self.lookback : i + 1]
            mean_price = sum(b.close for b in recent) / len(recent)
            current_price = bars[i].close
            deviation = (current_price - mean_price) / mean_price

            # 跌破均值下方 entry_threshold → 买入（赌回归）
            if position == "flat" and deviation <= -self.entry_threshold:
                signals.append(Signal(
                    date=bars[i].date,
                    action="buy",
                    fraction=1.0,
                    reason=f"价格 {current_price:.3f} 偏离均值 {mean_price:.3f} {deviation:+.2%}",
                ))
                position = "long"

            # 持有中，价格回归到均值附近 → 卖出
            elif position == "long" and abs(deviation) <= self.exit_threshold:
                signals.append(Signal(
                    date=bars[i].date,
                    action="sell",
                    fraction=1.0,
                    reason=f"价格 {current_price:.3f} 回归均值 {mean_price:.3f} {deviation:+.2%}",
                ))
                position = "flat"

        return signals


if __name__ == "__main__":
    from .data_loader import load_mock_etf_data
    bars = load_mock_etf_data("510300", days=252)
    strategy = MeanReversionStrategy()
    signals = strategy.generate_signals(bars)
    print(f"均值回归策略生成 {len(signals)} 个信号")
    for s in signals[:5]:
        print(f"  {s}")