# A 股 ETF/LOF 回测基础设施

> ⚠️ **本仓库仅供研究使用，不构成证券投资建议。** 历史回测不代表未来表现。

[![Python 3.9+](https://img.shields.io/badge/python-3.9+-blue)](https://www.python.org)
[![License: MIT](https://img.shields.io/badge/License-MIT-green)](LICENSE)
[![Tests](https://img.shields.io/badge/tests-11%20passed-brightgreen)](tests/)

A 股 ETF/LOF 回测框架，定位"数据工程 + 严谨研究基础设施"，**不卖稳赚策略**。

## 适用场景

- ✅ A 股 ETF/LOF 数据质量检查
- ✅ 折溢价套利信号扫描
- ✅ 网格 / 均值回归 / 折溢价策略的回测
- ✅ 教学演示（毕业论文、面试题）

## 不适用场景

- ❌ 实际证券交易（请用合规券商系统）
- ❌ "稳赚策略"宣传（不承诺收益）
- ❌ 投资建议（请咨询持牌投顾）
- ❌ 量化私募级别的回测（高频、tick 级、复杂衍生品）

## 快速开始

```bash
# 1. 安装依赖（仅标准库 + pytest，无需 akshare/pandas）
pip install pytest

# 2. 跑测试
pytest tests/ -v

# 3. 跑示例：网格策略在 252 天 mock 数据上
python -m etf_backtest.engine
```

输出示例：

```
✅ PASS 510300: 252 bars | missing=0 | zero_vol=0 | jumps=0

网格策略: 28 个信号

📊 回测指标
────────────────────────────────
总收益率:        +5.32%
年化收益率:      +5.43%
最大回撤:        3.21%
夏普比率:        1.85
胜率:            62.50%
交易次数:        16
总交易成本:      ¥1,243
────────────────────────────────
```

## 项目结构

```
a-share-etf-backtest/
├── etf_backtest/
│   ├── data_loader.py          # akshare mock 适配器
│   ├── data_quality.py         # 数据质量检查
│   ├── cost_model.py           # 交易成本模型
│   ├── premium_calculator.py   # 折溢价计算与套利信号
│   ├── strategy_base.py        # 策略基类
│   ├── strategy_grid.py        # 网格策略
│   ├── strategy_mean_rev.py    # 均值回归策略
│   ├── engine.py               # 回测引擎
│   ├── metrics.py              # 指标计算（夏普/回撤/胜率）
│   └── report.py               # 报告生成器
├── tests/test_basic.py         # 11 个测试
├── examples/                   # 示例脚本
└── docs/                       # 文档
```

## 3 个示例策略

### 1. 网格策略（Grid）

在价格区间内均匀布置 N 个网格，跌破下网格买入，涨破上网格卖出。

适合：震荡行情

参数：`lookback=60`, `grid_count=10`, `position_per_grid=0.1`

### 2. 均值回归（Mean Reversion）

价格偏离 N 日均线 > 阈值时开仓，回归均值附近时平仓。

适合：均值回归假设成立的标的

参数：`lookback=20`, `entry_threshold=0.03`, `exit_threshold=0.005`

### 3. 折溢价套利（Premium Arbitrage）

LOF/ETF 二级市场交易价 vs IOPV 偏离超过阈值时反向开仓。

适合：套利型 LOF（如 161725、163406 等）

参数：`buy_threshold=0.01`, `sell_threshold=0.02`

## 关键模块

### 数据质量检查

```python
from etf_backtest.data_loader import load_mock_etf_data
from etf_backtest.data_quality import check_quality

bars = load_mock_etf_data("510300", days=252)
report = check_quality(bars, "510300")
print(report.summary())  # ✅ PASS 510300: 252 bars | missing=0 | ...
```

### 交易成本模型

A 股 ETF/LOF 真实成本：

| 项目 | 默认值 |
|---|---|
| 佣金 | 万 3（最低 5 元）|
| 印花税（卖出）| 0.1% |
| 过户费 | 0.001% |
| 滑点 | 万 5 |

```python
from etf_backtest.cost_model import CostConfig

config = CostConfig(commission_rate=0.0001)  # 万 1
print(f"买入 1 万元成本: ¥{config.buy_cost(10000):.2f}")
```

### 报告生成

```python
from etf_backtest.report import generate_report

report_md = generate_report(
    result=result,
    strategy_name="网格策略",
    symbol="510300",
    quality_passed=True,
)
print(report_md)
```

输出包含：

- 数据质量检查结果
- 关键指标（总收益、夏普、最大回撤等）
- 前 20 条交易记录
- 风险提示（明确"非证券建议"）

## 接单服务定位

本仓库是主人**「金融数据」服务**（$2K-$8K/单）的**核心 demo**，对应客户原话可能是：

- "帮我做一套 ETF 持仓分析系统" → 直接演示 `data_quality.py`
- "把投资流程自动化，每天推机会日报" → 演示 `premium_calculator.py` + `strategy_base.py`
- "我们需要 ETF 回测工具，能严谨评估策略" → 演示完整 `engine.py` + `report.py`

配套仓库：

- [`zcode-finance-toolkit`](https://github.com/mazihua-lgtm/zcode-finance-toolkit) - A 股 ETF/LOF 数据诊断聚合仓
- [`etf-diagnosis-skill`](https://github.com/mazihua-lgtm/etf-diagnosis-skill) - ETF 诊断独立 Skill 仓
- 主人 ETFirst CLI（A股/ETF/LOF 场外基金查询工具）

## 重要声明

本仓库**仅供学习和研究使用**：

- ❌ **不提供投资建议**
- ❌ **不承诺任何收益**
- ❌ **不替代持牌投资顾问**
- ✅ 所有 mock 数据仅用于演示框架逻辑
- ✅ 任何策略都应做样本外验证 + 敏感性分析

## 贡献与反馈

欢迎提 Issue 或 PR。但请注意：

- 任何"稳赚策略"宣传都会被拒绝
- 任何真实账户交易数据不应提交
- 数据源请优先用 akshare / ETFirst，不要爬取交易平台

## License

MIT — see [LICENSE](LICENSE)

---

最后更新：2026-08
维护：[mazihua-lgtm](https://github.com/mazihua-lgtm)