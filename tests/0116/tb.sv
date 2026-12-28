// Question 0116: the page's SystemVerilog: the page's examples, and on random prices the
// known DP against best_return with a tax of 0, and best_return_short_fast (O(n^2)) against
// best_return_short (O(n^3)); a short never lowers the return.
module tb;
  //@page function automatic real best_return_no_tax
  //@page function automatic real best_return(
  //@page function automatic real best_return_short(
  //@page function automatic real best_return_short_fast

  int errors = 0;

  function automatic void same(string what, real got, real want);
    real d = got - want;
    if (d < 0.0) d = -d;
    if (d > 1.0e-9 * (1.0 + (want < 0.0 ? -want : want))) begin
      errors++;
      $display("%s: got %f, expected %f", what, got, want);
    end
  endfunction

  initial begin
    int  prices[$];
    real tax, rate, a, b;
    prices = '{100, 200, 196, 300};
    same("no tax", best_return_no_tax(prices, 0.01), 2.0 * 1.01 * 300.0 / 196.0 - 1.0);
    same("part a", best_return(prices, 0.25, 0.01), 1.5);
    same("part b", best_return_short(prices, 0.25, 0.01), 1.7975 * 274.0 / 196.0 - 1.0);
    same("part b fast", best_return_short_fast(prices, 0.25, 0.01), 1.7975 * 274.0 / 196.0 - 1.0);
    prices = '{100, 200, 100, 300};
    same("deep", best_return_short(prices, 0.25, 0.0), 5.25);
    same("deep, no short", best_return(prices, 0.25, 0.0), 3.375);
    prices = '{100};
    same("one day", best_return_short_fast(prices, 0.25, 0.01), 0.0);

    repeat (1500) begin
      prices.delete();
      repeat ($urandom_range(1, 14)) prices.push_back($urandom_range(1, 1) + $urandom_range(0, 60));
      tax  = $urandom_range(0, 10) / 10.0;
      rate = $urandom_range(0, 20) / 100.0;
      a = best_return(prices, tax, rate);
      b = best_return_short(prices, tax, rate);
      same("known DP", best_return_no_tax(prices, rate), best_return(prices, 0.0, rate));
      same("fast", best_return_short_fast(prices, tax, rate), b);
      if (b < a - 1.0e-9) errors++;
    end
    if (errors == 0) $display("PASS");
    else $display("FAIL errors=%0d", errors);
    $finish;
  end
endmodule
