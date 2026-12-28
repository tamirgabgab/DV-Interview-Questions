---
id: 116
title: מסחר במניות עם מס רווחי הון – לונג, מזומן ושורט
level: senior
difficulty: medium
kind: code
tags: [algorithms, dynamic-programming, python, systemverilog]
source: "הרחבה של בעיית המסחר הקלאסית במניה : כמה מניות, מס, ריבית ושורט"
added: 2026-12-28
---

## השאלה

נתונות כמה מניות, ולכל אחת מערך מחירים ש**ידוע מראש** : `stocks[s][j]` הוא המחיר של מניה s ביום j.
מתחילים ביום 0 עם סכום במזומן ובלי מניות. בכל יום בוחרים איפה הכסף : במניה 1, במניה 2, ..., או
במזומן. מה **התשואה הגדולה ביותר** שאפשר להשיג עד היום האחרון? יש שני פרמטרים :

- **מס רווחי הון, `tax` :** בכל מכירה ברווח משלמים אותו חלק מהרווח. הפסד לא ממוסה, ואי אפשר
  לקזז אותו מרווח אחר.
- **ריבית חסרת סיכון, `rate` :** מזומן גדל פי `1 + rate` בכל יום, בלי מס.

הכללים :

- **הכול או כלום :** בכל יום כל הכסף במניה אחת, או כולו במזומן. מותר לקנות שבר של מניה.
- **כמה עסקאות שרוצים,** בלי עמלות. מותר למכור מניה אחת ולקנות אחרת באותו יום.
- **ביום האחרון** מוכרים הכול ומשלמים מס. התשובה היא תשואה : 1.5 פירושו 150%.

השאלה ממשיכה את [לונג או שורט](../junior/0006-stock-max-profit-long-short.md), ששם יש מניה
אחת, עסקה אחת ואין מס.

??? interviewer "מה המראיין בודק"
    - **מה זוכרים בין יום ליום :** להגדיר מצב שמספיק כדי להמשיך ממנו, ולשים לב כשהמצב של
      הבעיה המוכרת כבר לא מספיק.
    - **בדיקה של פתרון מוכר :** להריץ אותו על דוגמה קטנה עם מס לפני שסומכים עליו.
    - **תרגום של כללים לקוד :** מתי משלמים, על איזה רווח, ואיזה כסף צובר ריבית.
    - **מהפשוט ליעיל :** להתחיל מפתרון נכון שקל להסביר, ואז לזהות איזו עבודה חוזרת על עצמה.

---

### סעיף א – כמה מניות או מזומן, עם מס

בכל יום אפשר להחזיק במניה אחת או במזומן, בלי שורט. כתבו פונקציה שמחזירה את התשואה הגדולה ביותר
אחרי מס.

**דוגמה :** שתי מניות, חמישה ימים, מס 25% וריבית 1% ליום.

| יום | 0 | 1 | 2 | 3 | 4 |
| --- | --- | --- | --- | --- | --- |
| מניה 1 | ‏100 | ‏130 | ‏100 | ‏95 | ‏160 |
| מניה 2 | ‏80 | ‏70 | ‏40 | ‏60 | ‏100 |

התשובה היא **תשואה 162.9%** : מניה 1 עד יום 1, מזומן עד יום 2, ומניה 2 עד הסוף. בלי מס היה כדאי
לעבור ביום 3 בחזרה למניה 1.

??? tip "רמז 1"
    פתרו קודם מניה אחת בלי מס. מה הסכום הגדול ביותר במזומן שאפשר להגיע אליו בכל יום, ומה מספר המניות
    הגדול ביותר?

??? tip "רמז 2"
    שני אנשים מחזיקים באותה מניה : לאחד יותר מניות, והשני קנה ביוקר יותר. מי מהם יישאר עם יותר כסף
    אחרי מס? האם אפשר לדעת בלי לדעת באיזה מחיר ימכרו?

??? tip "רמז 3"
    המס תלוי ביום הקנייה. עברו על כל המניות ועל כל ימי הקנייה האפשריים של המכירה שמתבצעת היום.

??? success "פתרון סעיף א"
    !!! answer "תשובה בקצרה"
        שומרים לכל יום את הסכום הגדול ביותר שאפשר להגיע אליו **במזומן**. אל יום j מגיעים בהמתנה
        מאתמול עם ריבית, או במכירה של מניה s שנקנתה ביום i, ולכן עוברים על כל המניות ועל כל ימי
        הקנייה. בדוגמה : **תשואה 162.9%**. עבור k מניות במשך n ימים הזמן הוא \( O(k n^2) \) והזיכרון \( O(n) \).

    <!-- cost: זמן \( O(k n^2) \) | זיכרון \( O(n) \) -->

    #### הרעיון { .sol-idea }

    **מניה אחת בלי מס, הפתרון המוכר.** מספיקים שני מספרים : הסכום הגדול ביותר במזומן ומספר המניות
    הגדול ביותר. מי שיש לו יותר מניות תמיד במצב טוב יותר, ולכן אין צורך לזכור מתי קנינו.

    **עם מס זה נשבר.** נניח שהמחירים הם 100, 200, 196, ואז מחיר רביעי. מי שמוכר ב-200 וקונה שוב ב-196 מקבל **פחות מניות**, כי שילם מס, אבל המס הבא
    שלו **קטן יותר**, כי קנה ביוקר. מי מהשניים עדיף? זה תלוי במחיר הבא. הנה שתי האפשרויות אחרי
    שלושה ימים זהים, על כל 100 ₪ :

    | המחיר ביום 3 | החזיק מיום 0 | מכר ב-200, קנה ב-196 | מה עדיף |
    | --- | --- | --- | --- |
    | ‏300 | ‏250 ₪ | ‏247.1 ₪ | להחזיק |
    | ‏206 | ‏179.5 ₪ | ‏183.5 ₪ | למכור ולקנות |

    לכן לא מספיק לזכור החזקה אחת "הכי טובה". זוכרים את הסכום במזומן בכל יום, ומנסים את **כל** ימי
    הקנייה.

    **וכמה מניות?** המצב נשאר **מספר אחד לכל יום**. לא צריך לבדוק כל מעבר אפשרי בין שתי מניות : כל
    מעבר הוא מכירה למזומן, ואז קנייה באותו יום. לכן מוסיפים רק לולאה על המניות.

    **הדוגמה על הגרף.** ביום 3 מניה 2 כבר עלתה מ-40 ל-60. מניה 1 תעלה מכאן קצת יותר ממנה, אבל המעבר
    מקדים את המס על הרווח ממניה 2, וזה עולה יותר ממה שמרוויחים ממנו.

    <!-- gen 0 -->

    <svg class="perf-chart" viewBox="0 0 640 290" role="img" aria-label="מחירי מניה 1 : 100, 130, 100, 95, 160. מחירי מניה 2 : 80, 70, 40, 60, 100. עם מס : מניה 1 עד יום 1, מזומן עד יום 2, ומניה 2 עד הסוף. בלי מס כדאי לעבור ביום 3 בחזרה למניה 1"><line class="grid" x1="46" x2="600" y1="250.0" y2="250.0"/><text class="tick" x="38" y="254.0" text-anchor="end">0</text><line class="grid" x1="46" x2="600" y1="193.0" y2="193.0"/><text class="tick" x="38" y="197.0" text-anchor="end">50</text><line class="grid" x1="46" x2="600" y1="136.0" y2="136.0"/><text class="tick" x="38" y="140.0" text-anchor="end">100</text><line class="grid" x1="46" x2="600" y1="79.0" y2="79.0"/><text class="tick" x="38" y="83.0" text-anchor="end">150</text><line class="grid" x1="46" x2="600" y1="22.0" y2="22.0"/><text class="tick" x="38" y="26.0" text-anchor="end">200</text><text class="tick" x="78.6" y="274" text-anchor="middle" direction="rtl">יום 0</text><text class="tick" x="208.9" y="274" text-anchor="middle" direction="rtl">יום 1</text><text class="tick" x="339.3" y="274" text-anchor="middle" direction="rtl">יום 2</text><text class="tick" x="469.6" y="274" text-anchor="middle" direction="rtl">יום 3</text><text class="tick" x="600.0" y="274" text-anchor="middle" direction="rtl">יום 4</text><line class="s1-line" x1="78.6" y1="136.0" x2="208.9" y2="101.8" stroke-width="1.5" stroke-linecap="round"/><line class="s1-line" x1="208.9" y1="101.8" x2="339.3" y2="136.0" stroke-width="1.5" stroke-linecap="round"/><line class="s1-line" x1="339.3" y1="136.0" x2="469.6" y2="141.7" stroke-width="1.5" stroke-linecap="round"/><line class="s1-line" x1="469.6" y1="141.7" x2="600.0" y2="67.6" stroke-width="1.5" stroke-linecap="round"/><line class="s2-line" x1="78.6" y1="158.8" x2="208.9" y2="170.2" stroke-width="1.5" stroke-linecap="round"/><line class="s2-line" x1="208.9" y1="170.2" x2="339.3" y2="204.4" stroke-width="1.5" stroke-linecap="round"/><line class="s2-line" x1="339.3" y1="204.4" x2="469.6" y2="181.6" stroke-width="1.5" stroke-linecap="round"/><line class="s2-line" x1="469.6" y1="181.6" x2="600.0" y2="136.0" stroke-width="1.5" stroke-linecap="round"/><line class="s1-line" x1="78.6" y1="136.0" x2="208.9" y2="101.8" stroke-width="6" stroke-linecap="round"/><line class="s2-line" x1="339.3" y1="204.4" x2="469.6" y2="181.6" stroke-width="6" stroke-linecap="round"/><line class="s2-line" x1="469.6" y1="181.6" x2="600.0" y2="136.0" stroke-width="6" stroke-linecap="round"/><line class="ink-line" x1="469.6" y1="141.7" x2="600.0" y2="67.6" stroke-width="6" stroke-linecap="round" stroke-dasharray="1 10"/><line class="s3-line" x1="208.9" y1="250.0" x2="339.3" y2="250.0" stroke-width="6" stroke-linecap="round"/><circle class="ink-dot" cx="78.6" cy="136.0" r="5"><title>מניה 1, יום 0 : מחיר 100</title></circle><text class="legend" x="78.6" y="123.0" text-anchor="middle" style="font-size:13px">100</text><circle class="ink-dot" cx="208.9" cy="101.8" r="5"><title>מניה 1, יום 1 : מחיר 130</title></circle><text class="legend" x="208.9" y="88.8" text-anchor="middle" style="font-size:13px">130</text><circle class="ink-dot" cx="339.3" cy="136.0" r="5"><title>מניה 1, יום 2 : מחיר 100</title></circle><text class="legend" x="339.3" y="123.0" text-anchor="middle" style="font-size:13px">100</text><circle class="ink-dot" cx="469.6" cy="141.7" r="5"><title>מניה 1, יום 3 : מחיר 95</title></circle><text class="legend" x="469.6" y="128.7" text-anchor="middle" style="font-size:13px">95</text><circle class="ink-dot" cx="600.0" cy="67.6" r="5"><title>מניה 1, יום 4 : מחיר 160</title></circle><text class="legend" x="600.0" y="54.6" text-anchor="middle" style="font-size:13px">160</text><circle class="ink-dot" cx="78.6" cy="158.8" r="5"><title>מניה 2, יום 0 : מחיר 80</title></circle><text class="legend" x="78.6" y="182.8" text-anchor="middle" style="font-size:13px">80</text><circle class="ink-dot" cx="208.9" cy="170.2" r="5"><title>מניה 2, יום 1 : מחיר 70</title></circle><text class="legend" x="208.9" y="194.2" text-anchor="middle" style="font-size:13px">70</text><circle class="ink-dot" cx="339.3" cy="204.4" r="5"><title>מניה 2, יום 2 : מחיר 40</title></circle><text class="legend" x="339.3" y="228.4" text-anchor="middle" style="font-size:13px">40</text><circle class="ink-dot" cx="469.6" cy="181.6" r="5"><title>מניה 2, יום 3 : מחיר 60</title></circle><text class="legend" x="469.6" y="205.6" text-anchor="middle" style="font-size:13px">60</text><circle class="ink-dot" cx="600.0" cy="136.0" r="5"><title>מניה 2, יום 4 : מחיר 100</title></circle><text class="legend" x="600.0" y="160.0" text-anchor="middle" style="font-size:13px">100</text><line class="axis" x1="46" x2="600" y1="250" y2="250"/></svg>

    <span class="viz-legend"><span><i class="s1"></i>מניה 1</span><span><i class="s2"></i>מניה 2</span><span><i class="s3"></i>במזומן</span><span><i class="ink"></i>הנקודות : המעבר שכדאי רק בלי מס, 157.4% במקום 162.9%</span></span>

    <!-- /gen -->

    #### השלבים { .sol-steps }

    <div class="steps" markdown>

    1. **המצב :** `cash[j]` הוא הסכום הגדול ביותר במזומן ביום j, על כל שקל של יום 0.
       ‏`cash[0] = 1`.

    2. **לחכות :** `cash[j - 1]` ועוד ריבית של יום אחד.

    3. **למכור היום :** לכל מניה ולכל יום קנייה i, מניה שנקנתה ב-`prices[i]` שווה אחרי מס את מחיר
       הקנייה ועוד הרווח נטו. מכפילים במספר המניות, `cash[i] / prices[i]`.

    4. **התשובה :** `cash` של היום האחרון, פחות 1.

    </div>

    הטבלה של הדוגמה, על כל 100 ₪. לכל מניה כתוב הסכום מיום הקנייה הטוב ביותר שלה, ובכל שורה הסכום
    המודגש הוא `cash` :

    | יום | לחכות | למכור את מניה 1 | למכור את מניה 2 |
    | --- | --- | --- | --- |
    | ‏1 | ‏101 | **122.5** (מיום 0) | ‏87.5 (מיום 0) |
    | ‏2 | **123.7** | ‏100 (מיום 0) | ‏70 (מיום 1) |
    | ‏3 | ‏125 | ‏117.5 (מיום 2) | **170.1** (מיום 2) |
    | ‏4 | ‏171.8 | ‏257.4 (מיום 3) | **262.9** (מיום 2) |

    **נסו בעצמכם.** התיבה מחשבת את `cash` יום אחרי יום, ומשווה את התוכנית שנבחרה לתוכנית שהייתה
    הכי טובה בלי מס. הורידו את המס ל-0 : באיזה מס הבחירה מתחלפת? אפשר גם לבחור כמה מניות וכמה
    ימים, ולהגריל מחירים.

    <div class="explorer" data-kind="capgain" data-mode="tax"></div>

    #### הקוד { .sol-code }

    קודם הפתרון המוכר, בלי מס :

    === "Python"
        ```python title="best_return_no_tax"
        def best_return_no_tax(stocks: list[list[float]], rate: float) -> float:
            """The known DP without tax: the most cash, and the most shares of each stock."""
            cash, shares = 1, [1 / prices[0] for prices in stocks]
            for j in range(1, len(stocks[0])):
                cash *= 1 + rate
                for s, prices in enumerate(stocks):
                    cash = max(cash, shares[s] * prices[j])        # (1)!
                for s, prices in enumerate(stocks):
                    shares[s] = max(shares[s], cash / prices[j])   # (2)!
            return cash - 1
        ```

        1. להמשיך לחכות, או למכור היום את מניה s.
        2. להמשיך להחזיק במניה s, או לקנות אותה היום בכל המזומן.

    === "SystemVerilog"
        ```systemverilog title="function best_return_no_tax"
        // The known DP without tax: the most cash, and the most shares of each stock.
        function automatic real best_return_no_tax(int stocks[$][$], real rate);
          real cash = 1.0;
          real shares[$];
          foreach (stocks[s]) shares.push_back(1.0 / stocks[s][0]);
          for (int j = 1; j < stocks[0].size(); j++) begin
            cash = cash * (1.0 + rate);
            foreach (shares[s])
              if (shares[s] * stocks[s][j] > cash) cash = shares[s] * stocks[s][j];      // (1)!
            foreach (shares[s])
              if (cash / stocks[s][j] > shares[s]) shares[s] = cash / stocks[s][j];      // (2)!
          end
          return cash - 1.0;
        endfunction
        ```

        1. להמשיך לחכות, או למכור היום את מניה s.
        2. לקנות היום את מניה s בכל המזומן, אם זה נותן יותר מניות שלה.

    ועכשיו עם מס. ‏`after_tax` משמשת גם את סעיף ב :

    === "Python"
        ```python title="best_return" linenums="1" hl_lines="11 12 13 14"
        def after_tax(gain: float, tax: float) -> float:
            """What is left of a gain; a loss is not taxed."""
            return gain - tax * max(0, gain)


        def best_return(stocks: list[list[float]], tax: float, rate: float) -> float:
            """Part a: cash[j] is the most cash on day j, for every 1 on day 0."""
            cash = [1]
            for j in range(1, len(stocks[0])):
                best = cash[j - 1] * (1 + rate)                          # (1)!
                for prices in stocks:
                    for i in range(j):
                        share = prices[i] + after_tax(prices[j] - prices[i], tax)   # (2)!
                        best = max(best, cash[i] * share / prices[i])    # (3)!
                cash.append(best)
            return cash[-1] - 1
        ```

        1. לחכות במזומן עוד יום.
        2. מה שמתקבל ממניה אחת : מחיר הקנייה ועוד הרווח נטו.
        3. ‏`cash[i] / prices[i]` הוא מספר המניות שנקנו ביום i.

    === "SystemVerilog"
        ```systemverilog title="function best_return" linenums="1" hl_lines="14 15 16 17"
        // What is left of a gain; a loss is not taxed.
        function automatic real after_tax(real gain, real tax);
          return gain > 0.0 ? gain * (1.0 - tax) : gain;
        endfunction

        // Part a: cash[j] is the most cash on day j, for every 1 on day 0.
        function automatic real best_return(int stocks[$][$], real tax, real rate);
          real cash[$] = '{1.0};
          real best, share;
          int  prices[$];
          for (int j = 1; j < stocks[0].size(); j++) begin
            best = cash[j - 1] * (1.0 + rate);                       // (1)!
            foreach (stocks[s]) begin
              prices = stocks[s];
              for (int i = 0; i < j; i++) begin
                share = prices[i] + after_tax(real'(prices[j] - prices[i]), tax);   // (2)!
                if (cash[i] * share / prices[i] > best)
                  best = cash[i] * share / prices[i];                // (3)!
              end
            end
            cash.push_back(best);
          end
          return cash[$] - 1.0;
        endfunction
        ```

        1. לחכות במזומן עוד יום.
        2. מה שמתקבל ממניה אחת : מחיר הקנייה ועוד הרווח נטו.
        3. ‏`cash[i] / prices[i]` הוא מספר המניות שנקנו ביום i.

    #### למה זה נכון { .sol-proof }

    **באינדוקציה על היום.** נניח ש-`cash` נכון לכל הימים שלפני j. תוכנית שנמצאת במזומן ביום j הגיעה
    לשם באחת משתי דרכים :

    - **היא הייתה במזומן גם אתמול.** אז היא מגיעה לכל היותר ל-`cash[j - 1]` ועוד ריבית.
    - **היא מכרה היום מניה s שנקנתה ביום i.** ביום i היה לה לכל היותר `cash[i]`, והמכפיל מ-i עד j תלוי רק
      בשני המחירים של s. לא משנה באיזו מניה החזיקו לפני יום i.

    בשני המקרים יותר כסף בהתחלה נותן יותר כסף בסוף, ולכן כדאי להתחיל מהסכום הגדול ביותר. הקוד בודק את
    כל האפשרויות האלה, ולכן `cash[j]` מדויק.

    **למה בלי מס מספיק מספר אחד לכל מניה?** מי שקנה ביום i ומוכר במחיר x ברווח מקבל

    \[ cash_i \cdot \left( S + (1 - S)\,\frac{x}{p_i} \right) \]

    כאשר S הוא המס ו-\( p_i \) הוא מחיר הקנייה. זה קו ישר ב-x. כש-S הוא 0 כל הקווים עוברים בראשית, והתלול
    ביותר תמיד מנצח : זה מי שיש לו הכי הרבה מניות. עם מס לכל קו יש גם גובה התחלתי, הקווים נחתכים,
    ואף אחד מהם לא תמיד הטוב ביותר.

    **הכול במניה אחת לא מגביל אותנו.** התוצאה פרופורציונית לסכום שמשקיעים, ולכן כל שקל הוא תוכנית בפני
    עצמה. אם מפצלים את הכסף בין כמה מניות או בין כמה תוכניות, אף חלק לא עובר את התוכנית הטובה ביותר.

    #### סיבוכיות { .sol-cost }

    זמן \( O(k n^2) \) : לכל יום עוברים על k מניות ועל כל ימי הקנייה שלפניו. זיכרון \( O(n) \) למערך `cash`,
    בלי תלות במספר המניות.

---

### סעיף ב – גם שורט, אבל רק מי שמחזיק במניות

עכשיו מותר להרוויח גם מירידה. **ביום שבו מוכרים מניה**, אפשר לשאול מהברוקר אותו מספר מניות
**של אותה מניה** ולמכור גם אותן. ביום מאוחר יותר קונים אותן בחזרה ומחזירים. הכללים :

- **רק אחרי החזקה :** צריך להחזיק במניות לפחות יום אחד לפני שמוכרים אותן ופותחים שורט.
- **הכסף :** הכסף ממכירת המניות שלי צובר ריבית. הכסף מהמניות המושאלות נעול, בלי ריבית.
- **לא קונים שום מניה כל עוד השורט פתוח.** ביום שבו סוגרים אותו כבר מותר לקנות, גם מניה אחרת.
- **המס :** רווח השורט ממוסה בנפרד, באותו `tax`. את השורט סוגרים עד היום האחרון.

**דוגמה :** אותם מחירים, מס 25% וריבית 1%. במקום לחכות במזומן בין יום 1 ליום 2, פותחים שורט על מניה 1
שיורדת מ-130 ל-100. **התשואה עולה מ-162.9% ל-210.7%**.

??? tip "רמז 1"
    מיום הקנייה ועד שכל הכסף שוב במזומן, כל מה שקורה תלוי במניה אחת ובשלושה ימים. מהם?

??? tip "רמז 2"
    כתבו מה מקבלים על מניה אחת שנקנתה ביום i, נמכרה ביום m עם שורט, והשורט נסגר ביום j. איזה חלק צובר
    ריבית?

??? tip "רמז 3"
    כדי לרדת מ-\( O(k n^3) \), קבעו את המניה ואת יום הקנייה והזיזו את יום הסגירה. בלי ריבית, איזה יום מכירה הוא
    תמיד הטוב ביותר?

??? success "פתרון סעיף ב"
    !!! answer "תשובה בקצרה"
        אותו `cash[j]`, עם דרך שלישית להגיע למזומן : קנייה של מניה s ביום i, מכירה ושורט ביום m, וסגירה
        היום. מעבר על כל הזוגות של i ו-m נותן \( O(k n^3) \). אם קובעים את s ואת i ומחזיקים מחסנית של ימי
        מכירה מועמדים, מגיעים ל-\( O(k n^2) \). בדוגמה : **תשואה 210.7%**.

    <!-- cost: זמן \( O(k n^2) \), הגרסה הפשוטה \( O(k n^3) \) | זיכרון \( O(n) \) -->

    #### הרעיון { .sol-idea }

    **מה השורט מוסיף?** למכור את המניות שלי ולקנות אותן בזול מותר כבר בסעיף א. השורט הוא **עוד** מכירה,
    של מניות מושאלות, והוא מרוויח מהירידה עצמה. הנה מניה אחת, במחירים `{100, 200, 100, 300}`,
    בלי ריבית, עם 100 ₪ ומס 25% :

    | יום | מה עושים | המזומן אחרי הפעולה |
    | --- | --- | --- |
    | ‏0 | קונים מניה אחת ב-100 | ‏0 ₪ |
    | ‏1 | מוכרים ב-200 ומשלמים מס 25 | ‏175 ₪ |
    | ‏1 | שואלים מניה אחת ומוכרים גם אותה ב-200 | ‏175 ₪, ועוד 200 ₪ נעולים |
    | ‏2 | קונים מניה ב-100 ומחזירים : רווח 100, מס 25 | ‏250 ₪ |
    | ‏2 | קונים 2.5 מניות ב-100 | ‏0 ₪ |
    | ‏3 | מוכרים ב-300 : רווח 500, מס 125 | **625 ₪** |

    התשואה היא 525%. בלי השורט היו קונים ביום 2 רק 1.75 מניות ומגיעים ל-437.5 ₪.

    **בדוגמה של השאלה** מוכרים את מניה 1 ב-130 ונשארים עם 122.5 ₪. בסעיף א הם גדלים עד יום 2 רק בריבית,
    ל-123.7 ₪. עם השורט מתווסף הרווח מהירידה ל-100, ומגיעים ל-146.2 ₪. את כולם משקיעים במניה 2.

    <!-- gen 1 -->

    <svg class="perf-chart" viewBox="0 0 640 290" role="img" aria-label="מחירי מניה 1 : 100, 130, 100, 95, 160. מחירי מניה 2 : 80, 70, 40, 60, 100. עם שורט : מניה 1 עד יום 1, שורט עליה עד יום 2, ומניה 2 עד הסוף"><line class="grid" x1="46" x2="600" y1="250.0" y2="250.0"/><text class="tick" x="38" y="254.0" text-anchor="end">0</text><line class="grid" x1="46" x2="600" y1="193.0" y2="193.0"/><text class="tick" x="38" y="197.0" text-anchor="end">50</text><line class="grid" x1="46" x2="600" y1="136.0" y2="136.0"/><text class="tick" x="38" y="140.0" text-anchor="end">100</text><line class="grid" x1="46" x2="600" y1="79.0" y2="79.0"/><text class="tick" x="38" y="83.0" text-anchor="end">150</text><line class="grid" x1="46" x2="600" y1="22.0" y2="22.0"/><text class="tick" x="38" y="26.0" text-anchor="end">200</text><text class="tick" x="78.6" y="274" text-anchor="middle" direction="rtl">יום 0</text><text class="tick" x="208.9" y="274" text-anchor="middle" direction="rtl">יום 1</text><text class="tick" x="339.3" y="274" text-anchor="middle" direction="rtl">יום 2</text><text class="tick" x="469.6" y="274" text-anchor="middle" direction="rtl">יום 3</text><text class="tick" x="600.0" y="274" text-anchor="middle" direction="rtl">יום 4</text><line class="s1-line" x1="78.6" y1="136.0" x2="208.9" y2="101.8" stroke-width="1.5" stroke-linecap="round"/><line class="s1-line" x1="208.9" y1="101.8" x2="339.3" y2="136.0" stroke-width="1.5" stroke-linecap="round"/><line class="s1-line" x1="339.3" y1="136.0" x2="469.6" y2="141.7" stroke-width="1.5" stroke-linecap="round"/><line class="s1-line" x1="469.6" y1="141.7" x2="600.0" y2="67.6" stroke-width="1.5" stroke-linecap="round"/><line class="s2-line" x1="78.6" y1="158.8" x2="208.9" y2="170.2" stroke-width="1.5" stroke-linecap="round"/><line class="s2-line" x1="208.9" y1="170.2" x2="339.3" y2="204.4" stroke-width="1.5" stroke-linecap="round"/><line class="s2-line" x1="339.3" y1="204.4" x2="469.6" y2="181.6" stroke-width="1.5" stroke-linecap="round"/><line class="s2-line" x1="469.6" y1="181.6" x2="600.0" y2="136.0" stroke-width="1.5" stroke-linecap="round"/><line class="s1-line" x1="78.6" y1="136.0" x2="208.9" y2="101.8" stroke-width="6" stroke-linecap="round"/><line class="s2-line" x1="339.3" y1="204.4" x2="469.6" y2="181.6" stroke-width="6" stroke-linecap="round"/><line class="s2-line" x1="469.6" y1="181.6" x2="600.0" y2="136.0" stroke-width="6" stroke-linecap="round"/><line class="s1-line" x1="208.9" y1="101.8" x2="339.3" y2="136.0" stroke-width="6" stroke-linecap="round" stroke-dasharray="7 11"/><circle class="ink-dot" cx="78.6" cy="136.0" r="5"><title>מניה 1, יום 0 : מחיר 100</title></circle><text class="legend" x="78.6" y="123.0" text-anchor="middle" style="font-size:13px">100</text><circle class="ink-dot" cx="208.9" cy="101.8" r="5"><title>מניה 1, יום 1 : מחיר 130</title></circle><text class="legend" x="208.9" y="88.8" text-anchor="middle" style="font-size:13px">130</text><circle class="ink-dot" cx="339.3" cy="136.0" r="5"><title>מניה 1, יום 2 : מחיר 100</title></circle><text class="legend" x="339.3" y="123.0" text-anchor="middle" style="font-size:13px">100</text><circle class="ink-dot" cx="469.6" cy="141.7" r="5"><title>מניה 1, יום 3 : מחיר 95</title></circle><text class="legend" x="469.6" y="128.7" text-anchor="middle" style="font-size:13px">95</text><circle class="ink-dot" cx="600.0" cy="67.6" r="5"><title>מניה 1, יום 4 : מחיר 160</title></circle><text class="legend" x="600.0" y="54.6" text-anchor="middle" style="font-size:13px">160</text><circle class="ink-dot" cx="78.6" cy="158.8" r="5"><title>מניה 2, יום 0 : מחיר 80</title></circle><text class="legend" x="78.6" y="182.8" text-anchor="middle" style="font-size:13px">80</text><circle class="ink-dot" cx="208.9" cy="170.2" r="5"><title>מניה 2, יום 1 : מחיר 70</title></circle><text class="legend" x="208.9" y="194.2" text-anchor="middle" style="font-size:13px">70</text><circle class="ink-dot" cx="339.3" cy="204.4" r="5"><title>מניה 2, יום 2 : מחיר 40</title></circle><text class="legend" x="339.3" y="228.4" text-anchor="middle" style="font-size:13px">40</text><circle class="ink-dot" cx="469.6" cy="181.6" r="5"><title>מניה 2, יום 3 : מחיר 60</title></circle><text class="legend" x="469.6" y="205.6" text-anchor="middle" style="font-size:13px">60</text><circle class="ink-dot" cx="600.0" cy="136.0" r="5"><title>מניה 2, יום 4 : מחיר 100</title></circle><text class="legend" x="600.0" y="160.0" text-anchor="middle" style="font-size:13px">100</text><line class="axis" x1="46" x2="600" y1="250" y2="250"/></svg>

    <span class="viz-legend"><span><i class="s1"></i>מניה 1</span><span><i class="s2"></i>מניה 2</span><span><i class="cg-key-short"></i>מקווקו : שורט על מניה 1</span><span><i class="ink"></i>ביחד : 210.7% אחרי מס</span></span>

    <!-- /gen -->

    #### השלבים { .sol-steps }

    <div class="steps" markdown>

    1. **הכסף שלי :** מניה שנקנתה ביום i ונמכרה ביום m נותנת `own`, מחיר הקנייה ועוד הרווח נטו. הסכום הזה
       צובר ריבית במשך `j - m` ימים.

    2. **השורט :** על כל מניה כזו מתווסף `prices[m] - prices[j]`, אחרי מס.

    3. **לכל יום j :** הטוב מבין לחכות, ובכל מניה לסיים לונג או לסיים שורט.

    4. **מהר יותר :** קובעים את המניה ואת i. בלי ריבית כדאי תמיד לבחור את יום המכירה **היקר ביותר** מאז הקנייה, כי
       הוא מגדיל את שני הרווחים. מספיק לזכור מקסימום אחד.

    5. **עם ריבית :** יום מוקדם וזול יותר יכול לעקוף, כי הכסף צבר יותר. לכן שומרים מחסנית של מועמדים,
       והטוב ביותר להיום נמצא בראשה.

    </div>

    **נסו בעצמכם.** בדוגמה "קונים כדי לשרט" המניה רק יורדת בהתחלה, ובכל זאת כדאי לקנות אותה ביום 0. למה?

    <div class="explorer" data-kind="capgain" data-mode="short"></div>

    #### הקוד { .sol-code }

    הגרסה הפשוטה, ישר מההגדרה :

    === "Python"
        ```python title="best_return_short" linenums="1" hl_lines="11 12"
        def best_return_short(stocks: list[list[float]], tax: float, rate: float) -> float:
            """Part b in O(k n^3): bought on day i, sold with a short on day m, covered on day j."""
            cash = [1]
            for j in range(1, len(stocks[0])):
                best = cash[j - 1] * (1 + rate)
                for prices in stocks:
                    for i in range(j):
                        share = prices[i] + after_tax(prices[j] - prices[i], tax)
                        for m in range(i + 1, j):                              # (1)!
                            own = prices[i] + after_tax(prices[m] - prices[i], tax)
                            short = after_tax(prices[m] - prices[j], tax)      # (2)!
                            share = max(share, own * (1 + rate) ** (j - m) + short)
                        best = max(best, cash[i] * share / prices[i])
                cash.append(best)
            return cash[-1] - 1
        ```

        1. ‏`i + 1` ולא `i` : צריך להחזיק במניות לפחות יום אחד.
        2. רווח השורט, בלי ריבית : הכסף מהמניות המושאלות נעול.

    === "SystemVerilog"
        ```systemverilog title="function best_return_short" linenums="1" hl_lines="14 15 16"
        // Part b in O(k n^3): bought on day i, sold with a short on day m, covered on day j.
        function automatic real best_return_short(int stocks[$][$], real tax, real rate);
          real cash[$] = '{1.0};
          real best, share, own, both;
          int  prices[$];
          for (int j = 1; j < stocks[0].size(); j++) begin
            best = cash[j - 1] * (1.0 + rate);
            foreach (stocks[s]) begin
              prices = stocks[s];
              for (int i = 0; i < j; i++) begin
                share = prices[i] + after_tax(real'(prices[j] - prices[i]), tax);
                for (int m = i + 1; m < j; m++) begin                           // (1)!
                  own  = prices[i] + after_tax(real'(prices[m] - prices[i]), tax);
                  both = own * (1.0 + rate) ** (j - m)
                       + after_tax(real'(prices[m] - prices[j]), tax);          // (2)!
                  if (both > share) share = both;
                end
                if (cash[i] * share / prices[i] > best) best = cash[i] * share / prices[i];
              end
            end
            cash.push_back(best);
          end
          return cash[$] - 1.0;
        endfunction
        ```

        1. ‏`i + 1` ולא `i` : צריך להחזיק במניות לפחות יום אחד.
        2. רווח השורט, בלי ריבית : הכסף מהמניות המושאלות נעול.

    הגרסה המהירה : לכל יום מכירה שני מספרים, `a` ו-`b`, והערך שלו הוא `a * growth + b` :

    === "Python"
        ```python title="best_return_short_fast" linenums="1" hl_lines="18 19 20 21 22"
        def value(day: tuple[float, float], growth: float) -> float:
            """What a sell day (a, b) is worth now, before the price of the cover."""
            return day[0] * growth + day[1]


        def best_return_short_fast(stocks: list[list[float]], tax: float, rate: float) -> float:
            """Part b in O(k n^2): per stock and buy day i, a stack of the sell days that can still win."""
            n = len(stocks[0])
            cash = [1] + [0] * (n - 1)
            for i in range(n):
                if i > 0:
                    cash[i] = max(cash[i], cash[i - 1] * (1 + rate))      # (1)!
                for prices in stocks:
                    growth, days = 1, []
                    for j in range(i + 1, n):
                        growth *= 1 + rate                               # (2)!
                        own = share = prices[i] + after_tax(prices[j] - prices[i], tax)
                        while len(days) > 1 and value(days[-2], growth) >= value(days[-1], growth):
                            days.pop()                                   # (3)!
                        if days:
                            share = max(share, value(days[-1], growth) - (1 - tax) * prices[j])
                        cash[j] = max(cash[j], cash[i] * share / prices[i])
                        push_day(days, (own / growth, (1 - tax) * prices[j]), growth)
            return cash[-1] - 1


        def push_day(days: list[tuple[float, float]], new: tuple[float, float], growth: float) -> None:
            """Add today as a sell day; the a's fall towards the top of the stack."""
            while days and days[-1][0] <= new[0]:                        # (4)!
                days.pop()
            if days and value(days[-1], growth) >= value(new, growth):   # (5)!
                return
            while len(days) > 1:
                (a1, b1), (a2, b2), (a3, b3) = days[-2], days[-1], new
                if (b3 - b2) * (a1 - a2) < (b2 - b1) * (a2 - a3):        # (6)!
                    break
                days.pop()
            days.append(new)
        ```

        1. כל המכירות שמגיעות ליום i כבר נבדקו, ולכן מכאן `cash[i]` סופי.
        2. ‏`growth` הוא הריבית שהצטברה מיום i עד היום.
        3. היום שמתחת לראש עקף אותו, והפער רק יגדל. הראש לא יחזור לנצח.
        4. היום החדש גם יקר יותר וגם צובר לפחות אותו דבר : הישן מיותר.
        5. היום החדש חלש כבר עכשיו, וצובר פחות : אין סיבה להכניס אותו.
        6. היום האמצעי יוצא אם הוא לא הטוב ביותר באף רגע, כי מי שמתחתיו עוקף את החדש לפניו.

    === "SystemVerilog"
        ```systemverilog title="function best_return_short_fast" linenums="1" hl_lines="40 41 42 43 44"
        typedef struct {
          real a, b;
        } day_t;

        // What a sell day is worth now, before the price of the cover.
        function automatic real value(day_t day, real growth);
          return day.a * growth + day.b;
        endfunction

        // Add today as a sell day; the a's fall towards the top of the stack.
        function automatic void push_day(ref day_t days[$], input day_t nw, input real growth);
          day_t lo, mid;
          while (days.size() > 0 && days[$].a <= nw.a) void'(days.pop_back());        // (1)!
          if (days.size() > 0 && value(days[$], growth) >= value(nw, growth)) return; // (2)!
          while (days.size() > 1) begin
            lo  = days[days.size() - 2];
            mid = days[$];
            if ((nw.b - mid.b) * (lo.a - mid.a) < (mid.b - lo.b) * (mid.a - nw.a)) break;
            void'(days.pop_back());                                                   // (3)!
          end
          days.push_back(nw);
        endfunction

        // Part b in O(k n^2): per stock and buy day i, a stack of the sell days that can still win.
        function automatic real best_return_short_fast(int stocks[$][$], real tax, real rate);
          real  cash[$], own, share, growth;
          day_t days[$], today;
          int   prices[$], n = stocks[0].size();
          for (int k = 0; k < n; k++) cash.push_back(k == 0 ? 1.0 : 0.0);
          for (int i = 0; i < n; i++) begin
            if (i > 0 && cash[i - 1] * (1.0 + rate) > cash[i])
              cash[i] = cash[i - 1] * (1.0 + rate);                                   // (4)!
            foreach (stocks[s]) begin
              prices = stocks[s];
              growth = 1.0;
              days.delete();
              for (int j = i + 1; j < n; j++) begin
                growth = growth * (1.0 + rate);
                own    = prices[i] + after_tax(real'(prices[j] - prices[i]), tax);
                share  = own;
                while (days.size() > 1 && value(days[days.size() - 2], growth) >= value(days[$], growth))
                  void'(days.pop_back());                                             // (5)!
                if (days.size() > 0 && value(days[$], growth) - (1.0 - tax) * prices[j] > share)
                  share = value(days[$], growth) - (1.0 - tax) * prices[j];
                if (cash[i] * share / prices[i] > cash[j]) cash[j] = cash[i] * share / prices[i];
                today.a = own / growth;
                today.b = (1.0 - tax) * prices[j];
                push_day(days, today, growth);
              end
            end
          end
          return cash[$] - 1.0;
        endfunction
        ```

        1. היום החדש גם יקר יותר וגם צובר לפחות אותו דבר : הישן מיותר.
        2. היום החדש חלש כבר עכשיו, וצובר פחות : אין סיבה להכניס אותו.
        3. היום האמצעי יוצא אם הוא לא הטוב ביותר באף רגע, כי מי שמתחתיו עוקף את החדש לפניו.
        4. כל המכירות שמגיעות ליום i כבר נבדקו, ולכן מכאן `cash[i]` סופי.
        5. היום שמתחת לראש עקף אותו, והפער רק יגדל. הראש לא יחזור לנצח.

    #### למה זה נכון { .sol-proof }

    **הגרסה הפשוטה.** כל עוד השורט פתוח לא קונים, ולכן מיום הקנייה ועד שהכול שוב במזומן יש בדיוק שתי
    אפשרויות : לונג, או לונג ואחריו שורט על אותה מניה. הטענה של סעיף א ממשיכה לעבוד, כי גם כאן התוצאה פרופורציונית
    ל-`cash[i]`.

    **הגרסה המהירה.** עבור מניה ויום קנייה קבועים, מניה שנמכרה ביום m שווה ביום j

    \[ own_m \cdot (1 + R)^{j - m} + (1 - S)\,p_m - (1 - S)\,p_j \]

    כאשר R היא הריבית ו-S הוא המס. האיבר האחרון זהה לכל ימי המכירה, ולכן משווים רק את שני הראשונים :

    - **יום m הוא קו ישר** במשתנה `growth`, הריבית שהצטברה מיום i. השיפוע הוא `a` והגובה הוא `b`.
    - **‏`growth` רק גדל.** אם קו עם שיפוע גדול יותר עקף את הראש, הוא יישאר מעליו, ומותר להוציא את הראש
      לתמיד.
    - **כל יום נכנס פעם אחת ויוצא לכל היותר פעם אחת,** ולכן העבודה לכל מניה ולכל יום קנייה היא \( O(n) \).

    **ומה עם שורט מפסיד?** הנוסחה מחשיבה הפסד בשורט כקטן ממה שהוא באמת. זה לא משנה את התשובה : גם כך הוא גרוע
    ממכירה באותו יום והמתנה במזומן, והאפשרות הזו כבר נבדקת.

    #### סיבוכיות { .sol-cost }

    הגרסה הפשוטה לוקחת \( O(k n^3) \), כי בכל מניה היא עוברת על כל השלשות של ימים. הגרסה המהירה לוקחת
    \( O(k n^2) \) זמן ו-\( O(n) \) זיכרון, למערך ולמחסנית.

## נקודות חשובות ושאלות המשך

??? trap "מלכודת : למצוא את התוכנית הטובה ביותר בלי מס, ואז להוריד את המס"
    בדוגמה של סעיף א התוכנית הזו עוברת ביום 3 ממניה 2 בחזרה למניה 1. לפני מס היא נותנת 231.7%, יותר
    מ-228.3% של התשובה הנכונה. אחרי מס היא נותנת 157.4% בלבד, והתשובה הנכונה נותנת 162.9%.

??? trap "מלכודת : להוסיף מס לפתרון המוכר עם שני המצבים"
    הפתרון זוכר לכל מניה החזקה אחת, זו עם הכי הרבה מניות. במניה אחת במחירים `{100, 200, 196, 206}` הוא נשאר עם המניות של
    יום 0 ומקבל 79.5%. התשובה הנכונה היא 83.5% : למכור ב-200 ולקנות ב-196.

??? trap "מלכודת : לבחור בכל יום את המניה שתעלה הכי הרבה מחר"
    בלי מס זה עובד, כי מעבר בין מניות לא עולה כלום. עם מס כל מעבר ברווח עולה כסף. בדוגמה של סעיף א הכלל
    הזה נותן שוב את התוכנית של 157.4%.

??? trap "מלכודת : בסעיף ב לוותר על כל מכירה בהפסד"
    במניה אחת במחירים `{100, 98, 60, 90}`, מס 25% וריבית 1%, קונים ב-100 ומוכרים ב-98 בהפסד, רק כדי שיהיה מותר לפתוח
    שורט עד 60. התשואה היא 75.3%, לעומת 40.3% בלי השורט.

??? followup "שאלות המשך"
    - **איך מחזירים גם את העסקאות עצמן?**

        ??? fu-answer "תשובה"
            שומרים ליד כל `cash[j]` את הבחירה שנתנה אותו : המתנה, או המניה והימים i ו-m. בסוף הולכים אחורה מהיום
            האחרון, כמו ב[תת-הסדרה העולה הארוכה ביותר](../junior/0084-longest-increasing-subsequence.md).
            הזמן לא משתנה.

    - **אפשר לפתור את סעיף א מהר יותר מ-k·n²?**

        ??? fu-answer "תשובה"
            כן, ב-\( O(k n \log n) \). בכל מניה כל יום קנייה הוא קו ישר במחיר המכירה, ובכל יום מחפשים את הקו הגבוה
            ביותר במחיר של היום. המחירים ידועים מראש, ולכן אפשר להשתמש בעץ Li Chao לכל מניה, על המחירים
            הממוינים שלה.

    - **מה אם גם הריבית ממוסה?**

        ??? fu-answer "תשובה"
            מחליפים את `rate` ב-`rate * (1 - tax)`. כל השאר נשאר כמו שהוא.

    - **מה אם מותר לקזז הפסדים?**

        ??? fu-answer "תשובה"
            בסעיף א כלום לא משתנה : עדיף מזומן על עסקה מפסידה, ולכן אין הפסדים בתוכנית הטובה ביותר. בסעיף ב
            זה כן משנה, כי לפעמים מפסידים בכוונה לפני שורט. בדוגמה של המלכודת אותה תוכנית עולה ל-76%. במקרה
            הכללי צריך לזכור גם את ההפסד שנשאר לקיזוז.

    - **מה אם יש עמלה על כל עסקה?**

        ??? fu-answer "תשובה"
            אם העמלה היא אחוז מהסכום, מכפילים בכל קנייה ובכל מכירה במה שנשאר אחריה. התוצאה עדיין פרופורציונית
            לכסף, והאלגוריתם לא משתנה. עמלה קבועה בשקלים שוברת את זה, והתשובה תלויה גם בסכום ההתחלתי.
