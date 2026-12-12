"""
Markowitz Walk-Forward Backtest with Transaction Costs
Assets: AAPL, MSFT, AMZN, JPM, TSLA
Period: 2020-03-13 to 2024-05-16
Rebalance: every 21 trading days
λ = 0.1, initial capital = $1,000,000, start equal-weight
"""

import yfinance as yf
import numpy as np
import pandas as pd
from scipy.optimize import minimize
import matplotlib.pyplot as plt

# ------------------------------------------------------------
# 1. Download data & compute log returns
# ------------------------------------------------------------
tickers = ["AAPL", "MSFT", "AMZN", "JPM", "TSLA"]
start = "2020-03-13"
end = "2024-05-17"   # 包含 05-16 收盘

# auto_adjust=False 保证拿到原始收盘价（符合题目要求）
data = yf.download(tickers, start=start, end=end, auto_adjust=False)["Close"]
prices = data.dropna()

# 对数收益率
log_ret = np.log(prices / prices.shift(1)).dropna()

print(f"Downloaded {len(prices)} days of prices")
print(f"Log return matrix shape: {log_ret.shape}\n")

# ------------------------------------------------------------
# 2. Parameters
# ------------------------------------------------------------
lam = 0.1                # risk aversion
window = 21              # rolling estimation window (days)
n = len(tickers)         # number of assets
capital = 1_000_000.0    # initial capital
cost_rate = 0.0025       # 25 bps per dollar traded (both sides)

# ------------------------------------------------------------
# 3. Markowitz optimizer (minimize λ w'Σw − w'μ)
# ------------------------------------------------------------
def markowitz(mu, Sigma):
    """
    Solve: min_w  λ wᵀΣw − wᵀμ
           s.t.  1ᵀw = 1,  w ≥ 0
    """
    def objective(w):
        return lam * w @ Sigma @ w - mu @ w

    constraints = [{"type": "eq", "fun": lambda w: np.sum(w) - 1}]
    bounds = [(0, None) for _ in range(n)]
    w0 = np.ones(n) / n

    result = minimize(objective, w0, method="SLSQP",
                      bounds=bounds, constraints=constraints)
    return result.x

# ------------------------------------------------------------
# 4. Walk-forward backtest
# ------------------------------------------------------------
# 记录每个交易日的权重、净值
weights_df = pd.DataFrame(index=prices.index, columns=tickers)
nav_no_cost = []   # 无成本净值
nav_with_cost = [] # 含成本净值

# 初始等权组合
prev_w = np.ones(n) / n
current_value = capital  # 当前组合市值（无成本口径）
current_value_cost = capital  # 含成本口径

for t in range(len(prices)):
    date = prices.index[t]

    # 每 21 天调仓（从第 21 天开始，因为需要前 21 天数据）
    if t >= window and t % window == 0:
        # 用前 21 天估计 μ 和 Σ（年化）
        mu = log_ret.iloc[t-window:t].mean().values * 252
        Sigma = log_ret.iloc[t-window:t].cov().values * 252

        # 求解新权重
        new_w = markowitz(mu, Sigma)

        # 计算换手率（新旧权重差的绝对值之和）
        turnover = np.sum(np.abs(new_w - prev_w))

        # 交易成本 = 换手金额 × 费率
        trade_amount = current_value_cost * turnover
        cost = trade_amount * cost_rate

        # 从含成本净值中扣除
        current_value_cost -= cost

        # 记录总成本（用于最后打印）
        if t == window:
            total_cost = cost
        else:
            total_cost += cost

        # 更新权重
        prev_w = new_w
    else:
        new_w = prev_w

    # 记录当日权重
    weights_df.loc[date] = new_w

    # 当日组合收益（用对数收益近似）
    if t > 0:
        daily_ret = log_ret.iloc[t].values @ new_w
        current_value *= np.exp(daily_ret)
        current_value_cost *= np.exp(daily_ret)

    nav_no_cost.append(current_value)
    nav_with_cost.append(current_value_cost)

# 转为 Series
nav_no_cost = pd.Series(nav_no_cost, index=prices.index)
nav_with_cost = pd.Series(nav_with_cost, index=prices.index)

# ------------------------------------------------------------
# 5. 输出 Weight 矩阵 W（每 21 天调仓时的权重）
# ------------------------------------------------------------
rebalance_dates = prices.index[window::window]
W = weights_df.loc[rebalance_dates].T   # 行=资产，列=调仓日期
W.columns = [d.strftime("%Y-%m-%d") for d in W.columns]

print("Weight matrix W (each column = rebalance date):")
print(W.round(4))
print()

# ------------------------------------------------------------
# 6. 输出总交易成本
# ------------------------------------------------------------
print(f"Total transaction cost = ${total_cost:,.2f}")

# ------------------------------------------------------------
# 7. 绘图：NAV（无成本 vs 含成本）
# ------------------------------------------------------------
plt.figure(figsize=(12, 6))
plt.plot(nav_no_cost.index, nav_no_cost, label="NAV (no cost)", linewidth=2)
plt.plot(nav_with_cost.index, nav_with_cost, label="NAV (with 25bps cost)", linewidth=2, linestyle="--")
plt.title("Portfolio NAV: Markowitz Walk-Forward (λ=0.1, rebalance 21d)")
plt.xlabel("Date")
plt.ylabel("Portfolio Value ($)")
plt.legend()
plt.grid(True)
plt.tight_layout()
plt.savefig("nav_plot.png", dpi=150)
plt.show()

# ------------------------------------------------------------
# 8. 简单总结
# ------------------------------------------------------------
print("\n=== Summary ===")
print(f"Final NAV (no cost):    ${nav_no_cost.iloc[-1]:,.2f}")
print(f"Final NAV (with cost):  ${nav_with_cost.iloc[-1]:,.2f}")
print(f"Total cost as % of final NAV: {total_cost / nav_with_cost.iloc[-1] * 100:.2f}%")
