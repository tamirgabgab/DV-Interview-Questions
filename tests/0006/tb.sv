module tb;
  //@page function automatic trade_t max_profit_brute
  //@page function automatic trade_t max_profit_fast
  //@page function automatic plan_t best_plan_brute
  //@page function automatic plan_t best_plan_fast

  int errors = 0;

  function automatic void check_trade(int prices[$], trade_t t);
    int gain;
    if (t.kind == "") begin
      if (t.profit != 0 || t.open_i != -1 || t.close_i != -1) errors++;
      return;
    end
    gain = prices[t.close_i] - prices[t.open_i];
    if (t.open_i >= t.close_i || t.profit <= 0) errors++;
    if (t.profit != ((t.kind == "long") ? gain : -gain)) errors++;
  endfunction

  initial begin
    int     prices[$];
    trade_t brute, fast;
    plan_t  plan, plan_ref;
    int     value, budget;
    prices = '{5, 8, 3, 9, 2, 6};
    fast = max_profit_fast(prices);
    if (fast.profit != 7 || fast.kind != "short" || fast.open_i != 3 || fast.close_i != 4) errors++;
    plan = best_plan_fast(prices, 50, 40);
    if (plan.start_sum != 90 || plan.final_sum != 180 || plan.profit != 90 || plan.kind != "long" ||
        plan.open_i != 4 || plan.close_i != 5 || plan.qty != 20) errors++;
    plan = best_plan_fast(prices, 50, 30);
    if (plan.profit != 80 || plan.kind != "short" || plan.qty != 10) errors++;

    repeat (3000) begin
      prices.delete();
      repeat ($urandom_range(0, 10)) prices.push_back($urandom_range(1, 20));
      brute = max_profit_brute(prices);
      fast  = max_profit_fast(prices);
      if (brute.profit != fast.profit) errors++;
      check_trade(prices, brute);
      check_trade(prices, fast);

      value    = $urandom_range(0, 80);
      budget   = $urandom_range(0, 80);
      plan_ref = best_plan_brute(prices, value, budget);
      plan     = best_plan_fast(prices, value, budget);
      if (plan.start_sum != value + budget || plan.final_sum - plan.start_sum != plan.profit) errors++;
      if (plan.profit != plan_ref.profit || plan.final_sum != plan_ref.final_sum || plan.profit < 0) errors++;
    end
    if (errors == 0) $display("PASS");
    else $display("FAIL errors=%0d", errors);
    $finish;
  end
endmodule
