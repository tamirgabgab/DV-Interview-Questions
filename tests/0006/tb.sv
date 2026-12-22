module tb;
  //@page function automatic trade_t max_profit_brute
  //@page function automatic trade_t max_profit_fast
  //@page function automatic sum_t best_sum_brute
  //@page function automatic sum_t best_sum_fast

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
    sum_t   res, res_ref;
    int     value, budget;
    prices = '{5, 8, 3, 9, 2, 6};
    fast = max_profit_fast(prices);
    if (fast.profit != 7 || fast.kind != "short" || fast.open_i != 3 || fast.close_i != 4) errors++;
    res = best_sum_fast(prices, 50, 40);
    if (res.final_sum != 390 || res.profit != 300) errors++;
    prices[5] = 1;                              // it falls after the sale: stay with the cash
    res = best_sum_fast(prices, 50, 40);
    if (res.final_sum != 130 || res.profit != 40) errors++;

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
      res_ref  = best_sum_brute(prices, value, budget);
      res      = best_sum_fast(prices, value, budget);
      if (res.final_sum - (value + budget) != res.profit || res.profit < 0) errors++;
      if (res.profit != res_ref.profit || res.final_sum != res_ref.final_sum) errors++;
    end
    if (errors == 0) $display("PASS");
    else $display("FAIL errors=%0d", errors);
    $finish;
  end
endmodule
