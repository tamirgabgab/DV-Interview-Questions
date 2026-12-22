# Change the prices and the money, and press Run
prices = [5, 8, 3, 9, 2, 6]

print("prices:          ", prices)
print("part a, brute:", max_profit_brute(prices))  # (7, 'short', 3, 4)
print("part a, fast: ", max_profit_fast(prices))  # (7, 'short', 3, 4)

stock_value, budget = 50, 40
plan = best_plan_fast(prices, stock_value, budget)
print("same as brute:", plan == best_plan_brute(prices, stock_value, budget))  # True
print("trade:", (plan.kind, plan.open_i, plan.close_i, plan.qty))  # ('long', 4, 5, 20)
print("start sum:", plan.start)  # 90
print("final sum:", plan.final)  # 180
print("profit:", plan.profit)  # 90
