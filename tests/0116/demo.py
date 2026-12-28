# Change the prices, the tax and the rate, and press Run
prices, tax, rate = [100, 200, 196, 300], 0.25, 0.01

print("no tax:  ", round(best_return_no_tax(prices, rate), 4))  # 2.0918
print("part a:  ", round(best_return(prices, tax, rate), 4))  # 1.5
print("part b:  ", round(best_return_short(prices, tax, rate), 4))  # 1.5128
print("O(n^2):  ", round(best_return_short_fast(prices, tax, rate), 4))  # 1.5128

print("206 last:", round(best_return([100, 200, 196, 206], tax, rate), 4))  # 0.8351
print("deep:    ", round(best_return_short([100, 200, 100, 300], tax, 0), 4))  # 5.25
