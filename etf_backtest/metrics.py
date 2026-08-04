"""回测指标计算

常用指标：
- 总收益率
- 年化收益率
- 最大回撤
- 夏普比率（简化版，无风险利率=0）
- 胜率
- 换手率
"""
from __future__ import annotations
import math
from typing import List
from .engine import BacktestResult, Trade


def total_return(result: BacktestResult) -> float:
    """总收益率"""
    return result.total_return_pct()


def annualized_return(result: BacktestResult, trading_days: int = 252) -> float:
    """年化收益率（假设 252 交易日）"""
    days = len(result.equity_curve)
    if days == 0:
        return 0.0
    total_ret = result.final_value / result.initial_capital
    years = days / trading_days
    if years <= 0:
        return 0.0
    return total_ret ** (1 / years) - 1


def max_drawdown(result: BacktestResult) -> float:
    """最大回撤（百分比，正数）"""
    if not result.equity_curve:
        return 0.0
    peak = result.equity_curve[0]
    max_dd = 0.0
    for value in result.equity_curve:
        peak = max(peak, value)
        dd = (peak - value) / peak if peak > 0 else 0
        max_dd = max(max_dd, dd)
    return max_dd


def sharpe_ratio(result: BacktestResult, trading_days: int = 252) -> float:
    """夏普比率（无风险利率=0）"""
    if len(result.equity_curve) < 2:
        return 0.0
    daily_returns = []
    for i in range(1, len(result.equity_curve)):
        prev = result.equity_curve[i - 1]
        curr = result.equity_curve[i]
        if prev > 0:
            daily_returns.append(curr / prev - 1)

    if not daily_returns:
        return 0.0

    mean_ret = sum(daily_returns) / len(daily_returns)
    variance = sum((r - mean_ret) ** 2 for r in daily_returns) / len(daily_returns)
    std = math.sqrt(variance)
    if std == 0:
        return 0.0
    return (mean_ret / std) * math.sqrt(trading_days)


def win_rate(result: BacktestResult) -> float:
    """胜率（盈利交易占比）"""
    if not result.trades:
        return 0.0
    # 简化：买入 + 卖出配对判断
    wins = 0
    total = 0
    open_prices: List[float] = []
    for trade in result.trades:
        if trade.action == "buy":
            open_prices.append(trade.price)
        elif trade.action == "sell" and open_prices:
            entry = open_prices.pop(0)
            if trade.price > entry:
                wins += 1
            total += 1
    return wins / total if total > 0 else 0.0


def total_trades(result: BacktestResult) -> int:
    return len(result.trades)


def total_costs(result: BacktestResult) -> float:
    return result.total_cost


def format_metrics(result: BacktestResult) -> str:
    """格式化所有指标为字符串"""
    return f"""
📊 回测指标
────────────────────────────────
总收益率:        {total_return(result):+.2%}
年化收益率:      {annualized_return(result):+.2%}
最大回撤:        {max_drawdown(result):.2%}
夏普比率:        {sharpe_ratio(result):.2f}
胜率:            {win_rate(result):.2%}
交易次数:        {total_trades(result)}
总交易成本:      ¥{total_costs(result):,.0f}
────────────────────────────────
"""


if __name__ == "__main__":
    from .data_loader import load_mock_etf_data
    from .strategy_grid import GridStrategy
    from .engine import BacktestEngine

    bars = load_mock_etf_data("510300", days=252)
    strategy = GridStrategy()
    signals = strategy.generate_signals(bars)
    engine = BacktestEngine(initial_capital=100000)
    result = engine.run(bars, signals)
    print(format_metrics(result))