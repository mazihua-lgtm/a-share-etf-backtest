"""网格策略 — 在价格区间内低买高卖

策略：
- 计算价格区间（默认最近 N 日的高低）
- 在区间内均匀布置 N 个网格
- 跌破下网格买入，涨破上网格卖出
"""
from __future__ import annotations
from typing import List
from .strategy_base import Strategy, Signal
from .data_loader import ETFBar


class GridStrategy(Strategy):
    """网格策略"""

    def __init__(
        self,
        name: str = "grid_default",
        lookback: int = 60,
        grid_count: int = 10,
        position_per_grid: float = 0.1,  # 每格仓位 10%
    ):
        super().__init__(name)
        self.lookback = lookback
        self.grid_count = grid_count
        self.position_per_grid = position_per_grid

    def generate_signals(self, bars: List[ETFBar]) -> List[Signal]:
        if len(bars) < self.lookback:
            return []

        signals: List[Signal] = []
        # 计算价格区间（lookback 日）
        recent = bars[-self.lookback:]
        high = max(b.high for b in recent)
        low = min(b.low for b in recent)
        if high <= low:
            return []

        # 网格价位
        grid_step = (high - low) / self.grid_count
        grid_levels = [low + i * grid_step for i in range(self.grid_count + 1)]

        last_signal_level: dict = {"buy": None, "sell": None}

        for bar in bars:
            price = bar.close
            # 找到当前价位所在的网格
            current_grid = 0
            for i in range(len(grid_levels) - 1):
                if grid_levels[i] <= price <= grid_levels[i + 1]:
                    current_grid = i
                    break

            # 跌穿下网格 → 买入
            if current_grid > 0 and last_signal_level["buy"] != current_grid:
                signals.append(Signal(
                    date=bar.date,
                    action="buy",
                    fraction=self.position_per_grid,
                    reason=f"价格 {price:.3f} 跌至网格 {current_grid}（{grid_levels[current_grid]:.3f}）",
                ))
                last_signal_level["buy"] = current_grid

            # 涨破上网格 → 卖出
            if current_grid < self.grid_count and last_signal_level["sell"] != current_grid:
                signals.append(Signal(
                    date=bar.date,
                    action="sell",
                    fraction=self.position_per_grid,
                    reason=f"价格 {price:.3f} 涨至网格 {current_grid}（{grid_levels[current_grid + 1]:.3f}）",
                ))
                last_signal_level["sell"] = current_grid

        return signals


if __name__ == "__main__":
    from .data_loader import load_mock_etf_data
    bars = load_mock_etf_data("510300", days=252)
    strategy = GridStrategy()
    signals = strategy.generate_signals(bars)
    print(f"网格策略生成 {len(signals)} 个信号")
    for s in signals[:5]:
        print(f"  {s}")