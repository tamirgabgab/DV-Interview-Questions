# Change the prices, the tax and the rate, and press Run
stocks = [
    [100, 130, 100, 95, 160],  # stock 1, day by day
    [80, 70, 40, 60, 100],  # stock 2
]
tax, rate = 0.25, 0.01

print("no tax:  ", round(best_return_no_tax(stocks, rate), 4))  # 2.3171
print("part a:  ", round(best_return(stocks, tax, rate), 4))  # 1.6292
print("part b:  ", round(best_return_short(stocks, tax, rate), 4))  # 2.1073
print("fast:    ", round(best_return_short_fast(stocks, tax, rate), 4))  # 2.1073

print("stock 1: ", round(best_return(stocks[:1], tax, rate), 4))  # 0.8909
print("stock 2: ", round(best_return(stocks[1:], tax, rate), 4))  # 1.1677
