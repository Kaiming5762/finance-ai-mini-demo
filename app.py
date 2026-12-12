import yfinance as yf
import numpy as np
import pandas as pd
from datetime import datetime

# 定义股票池和时间范围
tickers = ['AAPL', 'MSFT', 'AMZN', 'JPM', 'TSLA']
start_date = '2020-03-13'
end_date = '2024-05-16'

# 下载收盘价数据
data = yf.download(tickers, start=start_date, end=end_date)['Close']

# 计算对数收益率
log_returns = np.log(data / data.shift(1)).dropna()# 参数设置
lambda_ = 0.1
window_size = 21
n_assets = len(tickers)

# 初始化
nav = [1.0]  # 净值初始为1
weights_matrix = []  # 存储每个调仓日的权重

# 初始等权重组合
current_weights = np.ones(n_assets) / n_assets
weights_matrix.append(current_weights)

# 遍历数据，每21天进行一次调仓
for i in range(window_size, len(log_returns), window_size):
    # 过去21天的收益率数据
    hist_data = log_returns.iloc[i-window_size:i]
    
    # 计算样本均值和协方差
    mu = hist_data.mean().values
    Sigma = hist_data.cov().values
    
    # 求解 Markowitz 优化问题 (使用 qpsolvers 或 scipy)
    # 这里使用 scipy.optimize 作为示例
    from scipy.optimize import minimize
    
    def objective(w):
        return lambda_ * w @ Sigma @ w - w @ mu
    
    constraints = [{'type': 'eq', 'fun': lambda w: np.sum(w) - 1}]
    bounds = [(0, 1) for _ in range(n_assets)]
    result = minimize(objective, x0=current_weights, bounds=bounds, constraints=constraints)
    
    new_weights = result.x
    weights_matrix.append(new_weights)
    
    # 更新净值（假设每天收益为组合收益）
    # 这里需要计算从上次调仓到本次调仓之间的每日收益
    period_returns = log_returns.iloc[i-window_size:i]
    for r in period_returns.values:
        daily_return = np.dot(current_weights, r)
        nav.append(nav[-1] * (1 + daily_return))
    
    current_weights = new_weights

# 转换为数组
W = np.array(weights_matrix)
print("Portfolio Matrix W:")
print(W)transaction_cost_rate = 0.0025
total_transaction_costs = 0.0
nav_with_costs = [1.0]

# 重新计算，考虑交易成本
current_weights = np.ones(n_assets) / n_assets
for i in range(window_size, len(log_returns), window_size):
    # 计算调仓前的组合价值
    portfolio_value = nav_with_costs[-1] * 1e6  # 初始1M
    
    # 计算调仓后的权重
    hist_data = log_returns.iloc[i-window_size:i]
    mu = hist_data.mean().values
    Sigma = hist_data.cov().values
    
    # 求解优化问题
    result = minimize(objective, x0=current_weights, bounds=bounds, constraints=constraints)
    new_weights = result.x
    
    # 计算交易成本
    turnover = np.sum(np.abs(new_weights - current_weights))
    cost = turnover * portfolio_value * transaction_cost_rate
    total_transaction_costs += cost
    
    # 更新权重
    current_weights = new_weights
    
    # 更新净值（考虑成本）
    period_returns = log_returns.iloc[i-window_size:i]
    for r in period_returns.values:
        daily_return = np.dot(current_weights, r)
        nav_with_costs.append(nav_with_costs[-1] * (1 + daily_return) - cost / 1e6)  # 粗略处理

print(f"Total transaction costs: ${total_transaction_costs:.2f}")gamma = 1.0

def objective_with_cost(w, w_old):
    return lambda_ * w @ Sigma @ w - w @ mu + gamma * np.sum(np.abs(w - w_old))

# 在每次调仓时使用新的目标函数
# 其余逻辑与 (c) 类似，只需替换 objective 函数def annualized_sharpe(returns, risk_free_rate=0.02):
    excess_returns = returns - risk_free_rate / 252  # 日度无风险利率
    return np.sqrt(252) * np.mean(excess_returns) / np.std(returns)

def annualized_return(returns):
    total_return = np.prod(1 + returns) - 1
    return (1 + total_return) ** (252 / len(returns)) - 1

def max_drawdown(nav_series):
    peak = np.maximum.accumulate(nav_series)
    drawdown = (nav_series - peak) / peak
    return np.min(drawdown)

# 计算两个策略的日收益率序列，然后计算指标