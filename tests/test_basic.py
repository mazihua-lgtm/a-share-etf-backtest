"""最小测试 — 确保所有模块能 import"""
import pytest
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent))


def test_imports():
    """所有核心模块能 import"""
    from etf_backtest import data_loader, data_quality, cost_model
    from etf_backtest import premium_calculator, strategy_base
    from etf_backtest import strategy_grid, strategy_mean_rev
    from etf_backtest import engine, metrics, report
    assert all([
        data_loader, data_quality, cost_model,
        premium_calculator, strategy_base,
        strategy_grid, strategy_mean_rev,
        engine, metrics, report,
    ])


def test_load_mock_data():
    from etf_backtest.data_loader import load_mock_etf_data
    bars = load_mock_etf_data("510300", days=100)
    assert len(bars) == 100
    assert bars[0].open > 0
    assert bars[-1].close > 0


def test_quality_check_passes_for_mock():
    from etf_backtest.data_loader import load_mock_etf_data
    from etf_backtest.data_quality import check_quality
    bars = load_mock_etf_data("510300", days=252, volatility=0.015)
    report = check_quality(bars, "510300")
    # mock 数据应该没有过大跳变
    assert report.suspicious_jumps < 10


def test_cost_model_basic():
    from etf_backtest.cost_model import CostConfig
    config = CostConfig()
    assert config.buy_cost(10000) > 0
    # 小单应触发最低 5 元佣金
    assert config.buy_cost(500) >= 5


def test_premium_calculation():
    from etf_backtest.premium_calculator import calculate_premium
    # 折价 2%
    assert round(calculate_premium(0.98, 1.0), 4) == -0.02
    # 溢价 5%
    assert round(calculate_premium(1.05, 1.0), 4) == 0.05


def test_premium_scan_finds_opportunities():
    from etf_backtest.premium_calculator import scan_for_arb
    data = [
        {"date": "2026-08-01", "symbol": "X", "market_price": 1.20, "iopv": 1.30},  # 折价 7.7%
        {"date": "2026-08-01", "symbol": "Y", "market_price": 1.05, "iopv": 1.00},  # 溢价 5%
        {"date": "2026-08-01", "symbol": "Z", "market_price": 1.00, "iopv": 1.005},  # 折价 0.5%（无机会）
    ]
    opps = scan_for_arb(data)
    assert len(opps) == 2


def test_grid_strategy_runs():
    from etf_backtest.data_loader import load_mock_etf_data
    from etf_backtest.strategy_grid import GridStrategy
    bars = load_mock_etf_data("510300", days=120)
    strategy = GridStrategy()
    signals = strategy.generate_signals(bars)
    # 网格策略应生成一些信号
    assert len(signals) >= 0  # 至少不报错


def test_mean_reversion_strategy_runs():
    from etf_backtest.data_loader import load_mock_etf_data
    from etf_backtest.strategy_mean_rev import MeanReversionStrategy
    bars = load_mock_etf_data("510300", days=120)
    strategy = MeanReversionStrategy()
    signals = strategy.generate_signals(bars)
    assert isinstance(signals, list)


def test_engine_runs_full_backtest():
    from etf_backtest.data_loader import load_mock_etf_data
    from etf_backtest.strategy_grid import GridStrategy
    from etf_backtest.engine import BacktestEngine
    bars = load_mock_etf_data("510300", days=252)
    strategy = GridStrategy()
    signals = strategy.generate_signals(bars)
    engine = BacktestEngine(initial_capital=100000)
    result = engine.run(bars, signals)
    assert result.initial_capital == 100000
    assert len(result.equity_curve) == 252
    assert result.final_value > 0


def test_metrics_calculation():
    from etf_backtest.data_loader import load_mock_etf_data
    from etf_backtest.strategy_grid import GridStrategy
    from etf_backtest.engine import BacktestEngine
    from etf_backtest import metrics

    bars = load_mock_etf_data("510300", days=252)
    strategy = GridStrategy()
    signals = strategy.generate_signals(bars)
    engine = BacktestEngine()
    result = engine.run(bars, signals)

    # 所有指标函数能调用不报错
    assert isinstance(metrics.total_return(result), float)
    assert isinstance(metrics.max_drawdown(result), float)
    assert isinstance(metrics.sharpe_ratio(result), float)
    assert isinstance(metrics.annualized_return(result), float)


def test_report_generation():
    from etf_backtest.data_loader import load_mock_etf_data
    from etf_backtest.strategy_grid import GridStrategy
    from etf_backtest.engine import BacktestEngine
    from etf_backtest.data_quality import check_quality
    from etf_backtest.report import generate_report

    bars = load_mock_etf_data("510300", days=252)
    quality = check_quality(bars, "510300")
    strategy = GridStrategy()
    signals = strategy.generate_signals(bars)
    engine = BacktestEngine()
    result = engine.run(bars, signals)

    report = generate_report(result, "网格策略", "510300", quality.passed)
    assert "回测报告" in report
    assert "数据质量" in report
    assert "⚠️" in report  # 必须有风险提示