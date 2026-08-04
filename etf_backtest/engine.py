"""回测引擎

简化版事件驱动回测：
- 输入：K 线 + 信号
- 输出：交易记录 + 持仓状态 + 净值曲线
"""
from __future__ import annotations
from dataclasses import dataclass, field
from typing import List
from .data_loader import ETFBar
from .strategy_base import Signal
from .cost_model import CostConfig


@dataclass
class Trade:
    """单笔交易"""
    date: str
    action: str  # "buy" / "sell"
    price: float
    shares: int
    amount: float
    cost: float


@dataclass
class BacktestResult:
    """回测结果"""
    initial_capital: float
    final_value: float
    total_return: float
    total_cost: float
    trades: List[Trade] = field(default_factory=list)
    equity_curve: List[float] = field(default_factory=list)
    dates: List[str] = field(default_factory=list)

    def total_return_pct(self) -> float:
        return (self.final_value - self.initial_capital) / self.initial_capital


class BacktestEngine:
    """简化版回测引擎"""

    def __init__(self, initial_capital: float = 100000.0, cost_config: CostConfig | None = None):
        self.initial_capital = initial_capital
        self.cost = cost_config or CostConfig()

    def run(self, bars: List[ETFBar], signals: List[Signal]) -> BacktestResult:
        """执行回测

        Args:
            bars: K 线列表（按时间顺序）
            signals: 信号列表（不限顺序，会自动按日期排序）

        Returns:
            BacktestResult
        """
        # 按日期索引 K 线
        bar_by_date = {b.date: b for b in bars}
        # 按日期排序信号
        sorted_signals = sorted(signals, key=lambda s: s.date)

        cash = self.initial_capital
        shares = 0
        total_cost = 0.0
        trades: List[Trade] = []
        equity_curve: List[float] = []
        dates: List[str] = []

        # 遍历每一天
        signal_by_date: dict = {}
        for s in sorted_signals:
            signal_by_date.setdefault(s.date, []).append(s)

        for bar in bars:
            # 先执行当日信号
            if bar.date in signal_by_date:
                for sig in signal_by_date[bar.date]:
                    if sig.action == "buy" and cash > 0:
                        # 买入：扣除成本后能买的最大股数（A 股 100 股一手）
                        available = cash - self.cost.buy_cost(cash)
                        buy_shares = (int(available / bar.close) // 100) * 100
                        if buy_shares > 0:
                            amount = buy_shares * bar.close
                            cost = self.cost.buy_cost(amount)
                            cash -= (amount + cost)
                            shares += buy_shares
                            total_cost += cost
                            trades.append(Trade(
                                date=bar.date, action="buy",
                                price=bar.close, shares=buy_shares,
                                amount=amount, cost=cost,
                            ))
                    elif sig.action == "sell" and shares > 0:
                        sell_shares = int(shares * sig.fraction)
                        sell_shares = (sell_shares // 100) * 100
                        if sell_shares > 0:
                            amount = sell_shares * bar.close
                            cost = self.cost.sell_cost(amount)
                            cash += (amount - cost)
                            shares -= sell_shares
                            total_cost += cost
                            trades.append(Trade(
                                date=bar.date, action="sell",
                                price=bar.close, shares=sell_shares,
                                amount=amount, cost=cost,
                            ))

            # 记录当日净值
            equity = cash + shares * bar.close
            equity_curve.append(equity)
            dates.append(bar.date)

        final_value = cash + shares * bars[-1].close if bars else self.initial_capital
        return BacktestResult(
            initial_capital=self.initial_capital,
            final_value=final_value,
            total_return=final_value - self.initial_capital,
            total_cost=total_cost,
            trades=trades,
            equity_curve=equity_curve,
            dates=dates,
        )


if __name__ == "__main__":
    from .data_loader import load_mock_etf_data
    from .strategy_grid import GridStrategy
    from .data_quality import check_quality

    bars = load_mock_etf_data("510300", days=252)

    # 1. 数据质量
    quality = check_quality(bars, "510300")
    print(quality.summary())

    # 2. 生成信号
    strategy = GridStrategy()
    signals = strategy.generate_signals(bars)
    print(f"\n网格策略: {len(signals)} 个信号")

    # 3. 回测
    engine = BacktestEngine(initial_capital=100000)
    result = engine.run(bars, signals)
    print(f"\n回测结果:")
    print(f"  初始资金: ¥{result.initial_capital:,.0f}")
    print(f"  最终净值: ¥{result.final_value:,.0f}")
    print(f"  总收益:   {result.total_return_pct():+.2%}")
    print(f"  总成本:   ¥{result.total_cost:,.0f}")
    print(f"  交易次数: {len(result.trades)}")