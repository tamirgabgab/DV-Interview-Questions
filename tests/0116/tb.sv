// Question 0116: the page's SystemVerilog: the page's examples, and on random prices of one
// to three stocks the known DP against best_return with a tax of 0, and
// best_return_short_fast against best_return_short; a short never lowers the return, and
// neither does another stock.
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
    int  stocks[$][$], one[$][$], row[$];
    int  n;
    real tax, rate, a, b;
    row = '{100, 130, 100, 95, 160};
    stocks.push_back(row);
    row = '{80, 70, 40, 60, 100};
    stocks.push_back(row);
    same("no tax", best_return_no_tax(stocks, 0.01), 1.3 * 1.01 * 1.5 * 160.0 / 95.0 - 1.0);
    same("part a", best_return(stocks, 0.25, 0.01), 1.225 * 1.01 * 85.0 / 40.0 - 1.0);
    same("part b", best_return_short(stocks, 0.25, 0.01), 1.46225 * 85.0 / 40.0 - 1.0);
    same("part b fast", best_return_short_fast(stocks, 0.25, 0.01), 1.46225 * 85.0 / 40.0 - 1.0);
    row = '{100, 200, 100, 300};
    one.push_back(row);
    same("deep", best_return_short(one, 0.25, 0.0), 5.25);
    same("deep, no short", best_return(one, 0.25, 0.0), 3.375);
    one.delete();
    row = '{100};
    one.push_back(row);
    same("one day", best_return_short_fast(one, 0.25, 0.01), 0.0);

    repeat (1500) begin
      stocks.delete();
      n = $urandom_range(1, 12);
      repeat ($urandom_range(1, 3)) begin
        row.delete();
        repeat (n) row.push_back($urandom_range(1, 60));
        stocks.push_back(row);
      end
      one.delete();
      one.push_back(stocks[0]);
      tax  = $urandom_range(0, 10) / 10.0;
      rate = $urandom_range(0, 20) / 100.0;
      a = best_return(stocks, tax, rate);
      b = best_return_short(stocks, tax, rate);
      same("known DP", best_return_no_tax(stocks, rate), best_return(stocks, 0.0, rate));
      same("fast", best_return_short_fast(stocks, tax, rate), b);
      if (b < a - 1.0e-9 || a < best_return(one, tax, rate) - 1.0e-9) errors++;
    end
    if (errors == 0) $display("PASS");
    else $display("FAIL errors=%0d", errors);
    $finish;
  end
endmodule
