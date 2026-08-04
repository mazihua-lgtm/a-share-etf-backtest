"""交易成本模型

A 股 ETF/LOF 实际交易成本：
- 佣金：通常万 1-万 3（最低 5 元）
- 印花税：卖出收 0.1%（2026 年）
- 过户费：0.001%
- 滑点：市价单 0.01-0.05%

回测必须真实模拟这些，不能用 0 成本，否则会严重高估收益。
"""
from __future__ import annotations
from dataclasses import dataclass


@dataclass
class CostConfig:
    """单次交易成本配置"""
    commission_rate: float = 0.0003  # 佣金 万 3
    commission_min: float = 5.0     # 最低 5 元
    stamp_tax_rate: float = 0.001   # 印花税 0.1%（仅卖出）
    transfer_fee_rate: float = 0.00001  # 过户费
    slippage_rate: float = 0.0005   # 滑点 万 5

    def buy_cost(self, amount: float) -> float:
        """买入成本（不含印花税）"""
        commission = max(self.commission_min, amount * self.commission_rate)
        transfer = amount * self.transfer_fee_rate
        slippage = amount * self.slippage_rate
        return commission + transfer + slippage

    def sell_cost(self, amount: float) -> float:
        """卖出成本（含印花税）"""
        commission = max(self.commission_min, amount * self.commission_rate)
        transfer = amount * self.transfer_fee_rate
        stamp = amount * self.stamp_tax_rate
        slippage = amount * self.slippage_rate
        return commission + transfer + stamp + slippage


def round_to_lot(shares: int, lot_size: int = 100) -> int:
    """A 股 ETF 最小买入 100 份"""
    return (shares // lot_size) * lot_size


if __name__ == "__main__":
    config = CostConfig()
    buy_amount = 10000
    sell_amount = 10500
    print(f"买入 {buy_amount} 元成本: {config.buy_cost(buy_amount):.2f}")
    print(f"卖出 {sell_amount} 元成本: {config.sell_cost(sell_amount):.2f}")
    print(f"小单 1000 元买入成本: {config.buy_cost(1000):.2f}（最低 5 元触发）")