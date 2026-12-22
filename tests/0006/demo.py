# Change the prices and the money, and press Run
prices = [5, 8, 3, 9, 2, 6]

print("prices:          ", prices)
print("part a, brute:", max_profit_brute(prices))  # (7, 'short', 3, 4)
print("part a, fast: ", max_profit_fast(prices))  # (7, 'short', 3, 4)

stock_value, budget = 50, 40
final, profit = best_sum_fast(prices, stock_value, budget)
print("same as brute:", (final, profit) == best_sum_brute(prices, stock_value, budget))  # True
print("final sum:", final)  # 390
print("profit:", profit)  # 300
