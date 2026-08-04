"""策略基类

所有策略继承此基类，实现 generate_signals() 方法。
"""
from __future__ import annotations
from abc import ABC, abstractmethod
from typing import List
from .data_loader import ETFBar


class Signal:
    """交易信号"""
    def __init__(self, date: str, action: str, fraction: float = 1.0, reason: str = ""):
        self.date = date
        self.action = action  # "buy" / "sell"
        self.fraction = fraction  # 仓位比例（0-1）
        self.reason = reason

    def __repr__(self) -> str:
        return f"Signal({self.date}, {self.action}, {self.fraction:.0%}, '{self.reason}')"


class Strategy(ABC):
    """策略基类"""

    def __init__(self, name: str = "base"):
        self.name = name

    @abstractmethod
    def generate_signals(self, bars: List[ETFBar]) -> List[Signal]:
        """根据历史 K 线生成交易信号"""
        pass

    def __repr__(self) -> str:
        return f"{self.__class__.__name__}(name='{self.name}')"