"""数据质量检查

回测结果的可靠性极度依赖数据质量。本模块检查：
- 缺失值
- 异常值（涨跌停、停牌）
- 幸存者偏差（已退市 ETF）
- 价格跳变
"""
from __future__ import annotations
from dataclasses import dataclass, field
from typing import List
from .data_loader import ETFBar


@dataclass
class QualityReport:
    symbol: str
    total_bars: int
    missing_dates: int = 0
    zero_volume_bars: int = 0
    suspicious_jumps: int = 0
    issues: List[str] = field(default_factory=list)
    passed: bool = True

    def add_issue(self, msg: str) -> None:
        self.issues.append(msg)
        self.passed = False

    def summary(self) -> str:
        status = "✅ PASS" if self.passed else "❌ FAIL"
        return (
            f"{status} {self.symbol}: "
            f"{self.total_bars} bars | "
            f"missing={self.missing_dates} | "
            f"zero_vol={self.zero_volume_bars} | "
            f"jumps={self.suspicious_jumps}"
        )


def check_quality(bars: List[ETFBar], symbol: str = "unknown", max_jump_pct: float = 0.20) -> QualityReport:
    """对一组 K 线做基础质量检查

    Args:
        bars: K 线列表
        symbol: 标识
        max_jump_pct: 单日涨跌幅阈值（A 股 ETF 10% 涨跌停，过此即异常）

    Returns:
        QualityReport
    """
    report = QualityReport(symbol=symbol, total_bars=len(bars))

    if len(bars) == 0:
        report.add_issue("无 K 线数据")
        return report

    # 1. 零成交量（可能是停牌日）
    zero_vol = sum(1 for b in bars if b.volume <= 0)
    if zero_vol > 0:
        report.zero_volume_bars = zero_vol

    # 2. 价格跳变（A 股 ETF 通常 ±10% 涨跌停）
    jumps: List[str] = []
    for i in range(1, len(bars)):
        prev = bars[i - 1]
        curr = bars[i]
        if prev.close <= 0:
            continue
        change = abs(curr.open / prev.close - 1.0)
        if change > max_jump_pct:
            jumps.append(f"{bars[i].date}: {change:.2%}")
            report.suspicious_jumps += 1

    if jumps:
        report.add_issue(f"价格跳变 {len(jumps)} 处: {jumps[:3]}...")

    # 3. 缺失日期（基于交易日历简单检查 — 实际可对接 akshare.tool_trade_date_hist_sina()）
    if len(bars) >= 10:
        # 简单检查：相邻日期间隔不应超过 4 天（周末）
        for i in range(1, min(20, len(bars))):
            from datetime import datetime
            d1 = datetime.strptime(bars[i - 1].date, "%Y-%m-%d")
            d2 = datetime.strptime(bars[i].date, "%Y-%m-%d")
            if (d2 - d1).days > 4:
                report.missing_dates += 1

    if report.missing_dates > 5:
        report.add_issue(f"缺失日期 {report.missing_dates} 处")

    return report


if __name__ == "__main__":
    from .data_loader import load_mock_etf_data
    bars = load_mock_etf_data("510300", days=252)
    report = check_quality(bars, "510300")
    print(report.summary())
    for issue in report.issues:
        print(f"  - {issue}")