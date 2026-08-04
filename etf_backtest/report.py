"""回测报告生成器

输出 Markdown 格式报告，含：
- 基础信息
- 数据质量检查结果
- 策略参数
- 关键指标
- 交易记录
"""
from __future__ import annotations
from .engine import BacktestResult
from . import metrics


def generate_report(
    result: BacktestResult,
    strategy_name: str,
    symbol: str,
    quality_passed: bool,
) -> str:
    """生成 Markdown 回测报告

    Args:
        result: 回测结果
        strategy_name: 策略名称
        symbol: ETF 代码
        quality_passed: 数据质量是否通过

    Returns:
        Markdown 字符串
    """
    quality_status = "✅ 通过" if quality_passed else "❌ 不通过"

    report = f"""# 回测报告：{strategy_name} on {symbol}

> ⚠️ **本报告仅供研究使用，非证券投资建议。** 历史回测结果不代表未来表现。

## 数据质量

{quality_status}

详细指标见 `data_quality.py`。

## 策略参数

- 策略名称：`{strategy_name}`
- ETF 代码：`{symbol}`
- 初始资金：¥{result.initial_capital:,.0f}
- 持仓周期：{len(result.equity_curve)} 个交易日

## 关键指标

| 指标 | 数值 |
|---|---|
| 总收益率 | {metrics.total_return(result):+.2%} |
| 年化收益率 | {metrics.annualized_return(result):+.2%} |
| 最大回撤 | {metrics.max_drawdown(result):.2%} |
| 夏普比率 | {metrics.sharpe_ratio(result):.2f} |
| 胜率 | {metrics.win_rate(result):.2%} |
| 交易次数 | {metrics.total_trades(result)} |
| 总交易成本 | ¥{metrics.total_costs(result):,.0f} |

## 交易记录（前 20 条）

| # | 日期 | 操作 | 价格 | 数量 | 金额 | 成本 |
|---|---|---|---|---|---|---|
"""
    for i, trade in enumerate(result.trades[:20], 1):
        report += (
            f"| {i} | {trade.date} | {trade.action.upper()} | "
            f"¥{trade.price:.3f} | {trade.shares} | "
            f"¥{trade.amount:,.0f} | ¥{trade.cost:.0f} |\n"
        )

    if len(result.trades) > 20:
        report += f"\n*还有 {len(result.trades) - 20} 条交易未显示*\n"

    report += """

## 风险提示

- 上述结果基于 mock 数据生成，**不代表真实市场表现**
- A 股 ETF 实际交易受涨跌停（±10%）、停牌、流动性等限制
- 任何策略都应做样本外验证、敏感性分析、最大回撤评估
- 历史业绩不代表未来收益，请独立判断

---

报告生成时间：回测完成后由 `etf_backtest.report.generate_report()` 生成。
"""
    return report


if __name__ == "__main__":
    from .data_loader import load_mock_etf_data
    from .strategy_grid import GridStrategy
    from .engine import BacktestEngine
    from .data_quality import check_quality

    bars = load_mock_etf_data("510300", days=252)
    quality = check_quality(bars, "510300")
    strategy = GridStrategy()
    signals = strategy.generate_signals(bars)
    engine = BacktestEngine(initial_capital=100000)
    result = engine.run(bars, signals)
    report = generate_report(result, "网格策略", "510300", quality.passed)
    print(report[:2000])
    print(f"\n... 总长度 {len(report)} 字符")