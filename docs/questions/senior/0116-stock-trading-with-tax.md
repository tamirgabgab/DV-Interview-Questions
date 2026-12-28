---
id: 116
title: מסחר במניה עם מס רווחי הון – לונג, מזומן ושורט
level: senior
difficulty: medium
kind: code
tags: [algorithms, dynamic-programming, python, systemverilog]
source: "הרחבה של בעיית המסחר הקלאסית במניה, עם מס, ריבית ושורט"
added: 2026-12-28
---

## השאלה

נתון מערך `prices` של מחירי מניה אחת, והוא **ידוע מראש** : `prices[i]` הוא המחיר ביום i.
מתחילים ביום 0 עם סכום במזומן ובלי מניות. מה **התשואה הגדולה ביותר** שאפשר להשיג עד היום
האחרון? יש שני פרמטרים :

- **מס רווחי הון, `tax` :** בכל מכירה ברווח משלמים אותו חלק מהרווח. הפסד לא ממוסה, ואי אפשר
  לקזז אותו מרווח אחר.
- **ריבית חסרת סיכון, `rate` :** מזומן גדל פי `1 + rate` בכל יום, בלי מס.

הכללים :

- **הכול או כלום :** בכל יום כל הכסף במניה, או כולו במזומן. מותר לקנות שבר של מניה.
- **כמה עסקאות שרוצים,** בלי עמלות. מותר למכור ולקנות באותו יום.
- **ביום האחרון** מוכרים הכול ומשלמים מס. התשובה היא תשואה : 1.5 פירושו 150%.

השאלה ממשיכה את [לונג או שורט](../junior/0006-stock-max-profit-long-short.md), ששם מותרת עסקה
אחת ואין מס.

??? interviewer "מה המראיין בודק"
    - **מה זוכרים בין יום ליום :** להגדיר מצב שמספיק כדי להמשיך ממנו, ולשים לב כשהמצב של
      הבעיה המוכרת כבר לא מספיק.
    - **בדיקה של פתרון מוכר :** להריץ אותו על דוגמה קטנה עם מס לפני שסומכים עליו.
    - **תרגום של כללים לקוד :** מתי משלמים, על איזה רווח, ואיזה כסף צובר ריבית.
    - **מהפשוט ליעיל :** להתחיל מפתרון נכון שקל להסביר, ואז לזהות איזו עבודה חוזרת על עצמה.

---

### סעיף א – מניה או מזומן, עם מס

בכל יום אפשר להחזיק במניה או במזומן, בלי שורט. כתבו פונקציה שמחזירה את התשואה הגדולה ביותר
אחרי מס.

**דוגמה :** מחירים `{100, 200, 196, 300}`, מס 25% וריבית 1% ליום. בלי מס היה כדאי למכור ב-200
ולקנות שוב ב-196. עם מס התשובה היא **להחזיק עד הסוף, תשואה 150%**.

??? tip "רמז 1"
    פתרו קודם בלי מס. מה הסכום הגדול ביותר במזומן שאפשר להגיע אליו בכל יום, ומה מספר המניות
    הגדול ביותר?

??? tip "רמז 2"
    שני אנשים מחזיקים במניה : לאחד יותר מניות, והשני קנה ביוקר יותר. מי מהם יישאר עם יותר כסף
    אחרי מס? האם אפשר לדעת בלי לדעת באיזה מחיר ימכרו?

??? tip "רמז 3"
    המס תלוי ביום הקנייה. עברו על כל ימי הקנייה האפשריים של המכירה שמתבצעת היום.

??? success "פתרון סעיף א"
    !!! answer "תשובה בקצרה"
        שומרים לכל יום את הסכום הגדול ביותר שאפשר להגיע אליו **במזומן**. אל יום j מגיעים בהמתנה
        מאתמול עם ריבית, או במכירה של מניות שנקנו ביום i כלשהו, ולכן עוברים על כל ימי הקנייה
        שלפניו. בדוגמה : **תשואה 150%, החזקה מיום 0 עד יום 3**. זמן \( O(n^2) \), זיכרון \( O(n) \).

    <!-- cost: זמן \( O(n^2) \) | זיכרון \( O(n) \) -->

    #### הרעיון { .sol-idea }

    **בלי מס, הפתרון המוכר.** מספיקים שני מספרים : הסכום הגדול ביותר במזומן ומספר המניות הגדול
    ביותר. מי שיש לו יותר מניות תמיד במצב טוב יותר, ולכן אין צורך לזכור מתי קנינו.

    **עם מס זה נשבר.** מי שמוכר ב-200 וקונה שוב ב-196 מקבל **פחות מניות**, כי שילם מס, אבל המס הבא
    שלו **קטן יותר**, כי קנה ביוקר. מי מהשניים עדיף? זה תלוי במחיר הבא. הנה שתי האפשרויות אחרי
    שלושה ימים זהים, על כל 100 ₪ :

    | המחיר ביום 3 | החזיק מיום 0 | מכר ב-200, קנה ב-196 | מה עדיף |
    | --- | --- | --- | --- |
    | ‏300 | ‏250 ₪ | ‏247.1 ₪ | להחזיק |
    | ‏206 | ‏179.5 ₪ | ‏183.5 ₪ | למכור ולקנות |

    לכן לא מספיק לזכור החזקה אחת "הכי טובה". זוכרים את הסכום במזומן בכל יום, ומנסים את **כל** ימי
    הקנייה.

    **שתי התוכניות על הגרף.** הירידה מ-200 ל-196 קטנה מדי : המס של 25 ₪ שמשלמים ביום 1 במקום בסוף
    עולה יותר ממה שמרוויחים ממנה.

    <!-- gen 0 -->

    <svg class="perf-chart" viewBox="0 0 640 270" role="img" aria-label="מחיר המניה בארבעה ימים, 100, 200, 196, 300, ושתי תוכניות : להחזיק מיום 0 עד יום 3, או למכור ביום 1 ולקנות שוב ביום 2"><line class="grid" x1="46" x2="600" y1="232.0" y2="232.0"/><text class="tick" x="38" y="236.0" text-anchor="end">0</text><line class="grid" x1="46" x2="600" y1="202.0" y2="202.0"/><text class="tick" x="38" y="206.0" text-anchor="end">50</text><line class="grid" x1="46" x2="600" y1="172.0" y2="172.0"/><text class="tick" x="38" y="176.0" text-anchor="end">100</text><line class="grid" x1="46" x2="600" y1="142.0" y2="142.0"/><text class="tick" x="38" y="146.0" text-anchor="end">150</text><line class="grid" x1="46" x2="600" y1="112.0" y2="112.0"/><text class="tick" x="38" y="116.0" text-anchor="end">200</text><line class="grid" x1="46" x2="600" y1="82.0" y2="82.0"/><text class="tick" x="38" y="86.0" text-anchor="end">250</text><line class="grid" x1="46" x2="600" y1="52.0" y2="52.0"/><text class="tick" x="38" y="56.0" text-anchor="end">300</text><line class="grid" x1="46" x2="600" y1="22.0" y2="22.0"/><text class="tick" x="38" y="26.0" text-anchor="end">350</text><text class="tick" x="80.6" y="256" text-anchor="middle" direction="rtl">יום 0</text><text class="tick" x="253.7" y="256" text-anchor="middle" direction="rtl">יום 1</text><text class="tick" x="426.9" y="256" text-anchor="middle" direction="rtl">יום 2</text><text class="tick" x="600.0" y="256" text-anchor="middle" direction="rtl">יום 3</text><line class="s1-line" x1="80.6" y1="172.0" x2="600.0" y2="52.0" stroke-width="5" stroke-linecap="round"/><line class="s3-line" x1="80.6" y1="172.0" x2="253.7" y2="112.0" stroke-width="5" stroke-linecap="round" stroke-dasharray="2 9"/><line class="s3-line" x1="426.9" y1="114.4" x2="600.0" y2="52.0" stroke-width="5" stroke-linecap="round" stroke-dasharray="2 9"/><circle class="ink-dot" cx="80.6" cy="172.0" r="5"><title>יום 0 : מחיר 100</title></circle><text class="legend" x="80.6" y="159.0" text-anchor="middle" style="font-size:13px">100</text><circle class="ink-dot" cx="253.7" cy="112.0" r="5"><title>יום 1 : מחיר 200</title></circle><text class="legend" x="253.7" y="99.0" text-anchor="middle" style="font-size:13px">200</text><circle class="ink-dot" cx="426.9" cy="114.4" r="5"><title>יום 2 : מחיר 196</title></circle><text class="legend" x="426.9" y="138.4" text-anchor="middle" style="font-size:13px">196</text><circle class="ink-dot" cx="600.0" cy="52.0" r="5"><title>יום 3 : מחיר 300</title></circle><text class="legend" x="600.0" y="39.0" text-anchor="middle" style="font-size:13px">300</text><line class="axis" x1="46" x2="600" y1="232" y2="232"/></svg>

    <span class="viz-legend"><span><i class="s1"></i>להחזיק עד הסוף : 150% אחרי מס</span><span><i class="s3"></i>למכור ב-200 ולקנות ב-196 : 147.1% אחרי מס</span></span>

    <!-- /gen -->

    #### השלבים { .sol-steps }

    <div class="steps" markdown>

    1. **המצב :** `cash[j]` הוא הסכום הגדול ביותר במזומן ביום j, על כל שקל של יום 0.
       ‏`cash[0] = 1`.

    2. **לחכות :** `cash[j - 1]` ועוד ריבית של יום אחד.

    3. **למכור היום :** לכל יום קנייה i, מניה שנקנתה ב-`prices[i]` שווה אחרי מס את מחיר הקנייה ועוד
       הרווח נטו. מכפילים במספר המניות, `cash[i] / prices[i]`.

    4. **התשובה :** `cash` של היום האחרון, פחות 1.

    </div>

    הטבלה של הדוגמה, על כל 100 ₪. בכל שורה הסכום המודגש הוא הטוב ביותר :

    | יום | מחיר | לחכות | קנייה ביום 0 | קנייה ביום 1 | קנייה ביום 2 |
    | --- | --- | --- | --- | --- | --- |
    | ‏1 | ‏200 | ‏101 | **175** | – | – |
    | ‏2 | ‏196 | **176.75** | ‏172 | ‏171.5 | – |
    | ‏3 | ‏300 | ‏178.5 | **250** | ‏240.6 | ‏247.1 |

    **נסו בעצמכם.** התיבה מחשבת את `cash` יום אחרי יום, ומשווה את התוכנית שנבחרה לתוכנית שהייתה
    הכי טובה בלי מס. הורידו את המס ל-0 : באיזה מס הבחירה מתחלפת? אחר כך נסו את הדוגמה "הריבית
    מנצחת", או הגרילו מערך אקראי באורך שתבחרו.

    <div class="explorer" data-kind="capgain" data-mode="tax"></div>

    #### הקוד { .sol-code }

    קודם הפתרון המוכר, בלי מס :

    === "Python"
        ```python title="best_return_no_tax"
        def best_return_no_tax(prices: list[float], rate: float) -> float:
            """The known DP without tax: the most cash and the most shares so far."""
            cash, shares = 1, 1 / prices[0]
            for p in prices[1:]:
                cash = max(cash * (1 + rate), shares * p)   # (1)!
                shares = max(shares, cash / p)              # (2)!
            return cash - 1
        ```

        1. לחכות עם ריבית, או למכור היום.
        2. להמשיך להחזיק, או לקנות היום בכל המזומן.

    === "SystemVerilog"
        ```systemverilog title="function best_return_no_tax"
        // The known DP without tax: the most cash and the most shares so far.
        function automatic real best_return_no_tax(int prices[$], real rate);
          real cash = 1.0, shares = 1.0 / prices[0];
          for (int j = 1; j < prices.size(); j++) begin
            cash = cash * (1.0 + rate);                                      // (1)!
            if (shares * prices[j] > cash) cash = shares * prices[j];
            if (cash / prices[j] > shares) shares = cash / prices[j];        // (2)!
          end
          return cash - 1.0;
        endfunction
        ```

        1. לחכות עם ריבית. השורה הבאה בודקת אם עדיף למכור היום.
        2. לקנות היום בכל המזומן, אם זה נותן יותר מניות.

    ועכשיו עם מס. ‏`after_tax` משמשת גם את סעיף ב :

    === "Python"
        ```python title="best_return" linenums="1" hl_lines="11 12 13"
        def after_tax(gain: float, tax: float) -> float:
            """What is left of a gain; a loss is not taxed."""
            return gain - tax * max(0, gain)


        def best_return(prices: list[float], tax: float, rate: float) -> float:
            """Part a: cash[j] is the most cash on day j, for every 1 on day 0."""
            cash = [1]
            for j in range(1, len(prices)):
                best = cash[j - 1] * (1 + rate)                          # (1)!
                for i in range(j):
                    share = prices[i] + after_tax(prices[j] - prices[i], tax)   # (2)!
                    best = max(best, cash[i] * share / prices[i])        # (3)!
                cash.append(best)
            return cash[-1] - 1
        ```

        1. לחכות במזומן עוד יום.
        2. מה שמתקבל ממניה אחת : מחיר הקנייה ועוד הרווח נטו.
        3. ‏`cash[i] / prices[i]` הוא מספר המניות שנקנו ביום i.

    === "SystemVerilog"
        ```systemverilog title="function best_return" linenums="1" hl_lines="13 14 15"
        // What is left of a gain; a loss is not taxed.
        function automatic real after_tax(real gain, real tax);
          return gain > 0.0 ? gain * (1.0 - tax) : gain;
        endfunction

        // Part a: cash[j] is the most cash on day j, for every 1 on day 0.
        function automatic real best_return(int prices[$], real tax, real rate);
          real cash[$] = '{1.0};
          real best, share;
          for (int j = 1; j < prices.size(); j++) begin
            best = cash[j - 1] * (1.0 + rate);                       // (1)!
            for (int i = 0; i < j; i++) begin
              share = prices[i] + after_tax(real'(prices[j] - prices[i]), tax);   // (2)!
              if (cash[i] * share / prices[i] > best)
                best = cash[i] * share / prices[i];                  // (3)!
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
    - **היא מכרה היום מניות שנקנו ביום i.** ביום i היה לה לכל היותר `cash[i]`, והמכפיל מ-i עד j תלוי רק
      בשני המחירים.

    בשני המקרים יותר כסף בהתחלה נותן יותר כסף בסוף, ולכן כדאי להתחיל מהסכום הגדול ביותר. הקוד בודק את
    כל האפשרויות האלה, ולכן `cash[j]` מדויק.

    **למה שני מספרים מספיקים רק בלי מס?** מי שקנה ביום i ומוכר במחיר x ברווח מקבל

    \[ cash_i \cdot \left( S + (1 - S)\,\frac{x}{p_i} \right) \]

    כאשר S הוא המס ו-\( p_i \) הוא מחיר הקנייה. זה קו ישר ב-x. כש-S הוא 0 כל הקווים עוברים בראשית, והתלול
    ביותר תמיד מנצח : זה מי שיש לו הכי הרבה מניות. עם מס לכל קו יש גם גובה התחלתי, הקווים נחתכים,
    ואף אחד מהם לא תמיד הטוב ביותר.

    **הכול או כלום לא מגביל אותנו.** התוצאה פרופורציונית לסכום שמשקיעים, ולכן כל שקל הוא תוכנית בפני
    עצמה. אם מפצלים את הכסף בין תוכניות, אף חלק לא עובר את התוכנית הטובה ביותר.

    #### סיבוכיות { .sol-cost }

    זמן \( O(n^2) \) : לכל יום עוברים על כל ימי הקנייה שלפניו. זיכרון \( O(n) \) למערך `cash`.

---

### סעיף ב – גם שורט, אבל רק מי שמחזיק במניות

עכשיו מותר להרוויח גם מירידה. **ביום שבו מוכרים את המניות**, אפשר לשאול מהברוקר אותו מספר מניות
ולמכור גם אותן. ביום מאוחר יותר קונים אותן בחזרה ומחזירים. הכללים :

- **רק אחרי החזקה :** צריך להחזיק במניות לפחות יום אחד לפני שמוכרים אותן ופותחים שורט.
- **הכסף :** הכסף ממכירת המניות שלי צובר ריבית. הכסף מהמניות המושאלות נעול, בלי ריבית.
- **לא קונים מניות כל עוד השורט פתוח.** ביום שבו סוגרים אותו כבר מותר לקנות.
- **המס :** רווח השורט ממוסה בנפרד, באותו `tax`. את השורט סוגרים עד היום האחרון.

**דוגמה :** אותם מחירים, `{100, 200, 196, 300}`, מס 25% וריבית 1%. עכשיו **כדאי** למכור ב-200, עם
שורט עד 196, ולקנות שוב : **תשואה 151.3%** במקום 150%.

??? tip "רמז 1"
    מיום הקנייה ועד שכל הכסף שוב במזומן, כל מה שקורה תלוי בשלושה ימים בלבד. מהם?

??? tip "רמז 2"
    כתבו מה מקבלים על מניה אחת שנקנתה ביום i, נמכרה ביום m עם שורט, והשורט נסגר ביום j. איזה חלק צובר
    ריבית?

??? tip "רמז 3"
    כדי לרדת מ-\( O(n^3) \), קבעו את יום הקנייה והזיזו את יום הסגירה. בלי ריבית, איזה יום מכירה הוא
    תמיד הטוב ביותר?

??? success "פתרון סעיף ב"
    !!! answer "תשובה בקצרה"
        אותו `cash[j]`, עם דרך שלישית להגיע למזומן : קנייה ביום i, מכירה ושורט ביום m, וסגירה היום.
        מעבר על כל הזוגות של i ו-m נותן \( O(n^3) \). אם קובעים את i ומחזיקים מחסנית של ימי מכירה
        מועמדים, מגיעים ל-\( O(n^2) \). בדוגמה : **תשואה 151.3%**.

    <!-- cost: זמן \( O(n^2) \), הגרסה הפשוטה \( O(n^3) \) | זיכרון \( O(n) \) -->

    #### הרעיון { .sol-idea }

    **מה השורט מוסיף?** למכור את המניות שלי ולקנות אותן בזול מותר כבר בסעיף א. השורט הוא **עוד** מכירה,
    של מניות מושאלות, והוא מרוויח מהירידה עצמה. הנה המחירים `{100, 200, 100, 300}` בלי ריבית,
    עם 100 ₪ ומס 25% :

    | יום | מה עושים | המזומן אחרי הפעולה |
    | --- | --- | --- |
    | ‏0 | קונים מניה אחת ב-100 | ‏0 ₪ |
    | ‏1 | מוכרים ב-200 ומשלמים מס 25 | ‏175 ₪ |
    | ‏1 | שואלים מניה אחת ומוכרים גם אותה ב-200 | ‏175 ₪, ועוד 200 ₪ נעולים |
    | ‏2 | קונים מניה ב-100 ומחזירים : רווח 100, מס 25 | ‏250 ₪ |
    | ‏2 | קונים 2.5 מניות ב-100 | ‏0 ₪ |
    | ‏3 | מוכרים ב-300 : רווח 500, מס 125 | **625 ₪** |

    התשואה היא 525%. בלי השורט היו קונים ביום 2 רק 1.75 מניות ומגיעים ל-437.5 ₪.

    **בדוגמה של השאלה** הירידה קטנה, אבל עכשיו היא מרוויחה פעמיים : קונים בחזרה בזול, וגם השורט
    מרוויח 4 ₪ למניה לפני מס. זה מספיק כדי להפוך את ההחלטה של סעיף א.

    <!-- gen 1 -->

    <svg class="perf-chart" viewBox="0 0 640 270" role="img" aria-label="אותם מחירים עם שורט : מניה מיום 0 עד יום 1, שורט מיום 1 עד יום 2, ומניה מיום 2 עד יום 3"><line class="grid" x1="46" x2="600" y1="232.0" y2="232.0"/><text class="tick" x="38" y="236.0" text-anchor="end">0</text><line class="grid" x1="46" x2="600" y1="202.0" y2="202.0"/><text class="tick" x="38" y="206.0" text-anchor="end">50</text><line class="grid" x1="46" x2="600" y1="172.0" y2="172.0"/><text class="tick" x="38" y="176.0" text-anchor="end">100</text><line class="grid" x1="46" x2="600" y1="142.0" y2="142.0"/><text class="tick" x="38" y="146.0" text-anchor="end">150</text><line class="grid" x1="46" x2="600" y1="112.0" y2="112.0"/><text class="tick" x="38" y="116.0" text-anchor="end">200</text><line class="grid" x1="46" x2="600" y1="82.0" y2="82.0"/><text class="tick" x="38" y="86.0" text-anchor="end">250</text><line class="grid" x1="46" x2="600" y1="52.0" y2="52.0"/><text class="tick" x="38" y="56.0" text-anchor="end">300</text><line class="grid" x1="46" x2="600" y1="22.0" y2="22.0"/><text class="tick" x="38" y="26.0" text-anchor="end">350</text><text class="tick" x="80.6" y="256" text-anchor="middle" direction="rtl">יום 0</text><text class="tick" x="253.7" y="256" text-anchor="middle" direction="rtl">יום 1</text><text class="tick" x="426.9" y="256" text-anchor="middle" direction="rtl">יום 2</text><text class="tick" x="600.0" y="256" text-anchor="middle" direction="rtl">יום 3</text><line class="s1-line" x1="80.6" y1="172.0" x2="253.7" y2="112.0" stroke-width="5" stroke-linecap="round"/><line class="s2-line" x1="253.7" y1="112.0" x2="426.9" y2="114.4" stroke-width="5" stroke-linecap="round"/><line class="s1-line" x1="426.9" y1="114.4" x2="600.0" y2="52.0" stroke-width="5" stroke-linecap="round"/><circle class="ink-dot" cx="80.6" cy="172.0" r="5"><title>יום 0 : מחיר 100</title></circle><text class="legend" x="80.6" y="159.0" text-anchor="middle" style="font-size:13px">100</text><circle class="ink-dot" cx="253.7" cy="112.0" r="5"><title>יום 1 : מחיר 200</title></circle><text class="legend" x="253.7" y="99.0" text-anchor="middle" style="font-size:13px">200</text><circle class="ink-dot" cx="426.9" cy="114.4" r="5"><title>יום 2 : מחיר 196</title></circle><text class="legend" x="426.9" y="138.4" text-anchor="middle" style="font-size:13px">196</text><circle class="ink-dot" cx="600.0" cy="52.0" r="5"><title>יום 3 : מחיר 300</title></circle><text class="legend" x="600.0" y="39.0" text-anchor="middle" style="font-size:13px">300</text><line class="axis" x1="46" x2="600" y1="232" y2="232"/></svg>

    <span class="viz-legend"><span><i class="s1"></i>מחזיקים במניה</span><span><i class="s2"></i>שורט, אחרי שמכרנו את המניות</span><span><i class="ink"></i>ביחד : 151.3% אחרי מס</span></span>

    <!-- /gen -->

    #### השלבים { .sol-steps }

    <div class="steps" markdown>

    1. **הכסף שלי :** מניה שנקנתה ביום i ונמכרה ביום m נותנת `own`, מחיר הקנייה ועוד הרווח נטו. הסכום הזה
       צובר ריבית במשך `j - m` ימים.

    2. **השורט :** על כל מניה כזו מתווסף `prices[m] - prices[j]`, אחרי מס.

    3. **לכל יום j :** הטוב מבין לחכות, לסיים לונג, ולסיים שורט.

    4. **מהר יותר :** קובעים את i. בלי ריבית כדאי תמיד לבחור את יום המכירה **היקר ביותר** מאז הקנייה, כי
       הוא מגדיל את שני הרווחים. מספיק לזכור מקסימום אחד.

    5. **עם ריבית :** יום מוקדם וזול יותר יכול לעקוף, כי הכסף צבר יותר. לכן שומרים מחסנית של מועמדים,
       והטוב ביותר להיום נמצא בראשה.

    </div>

    **נסו בעצמכם.** בדוגמה "קונים כדי לשרט" המניה רק יורדת בהתחלה, ובכל זאת כדאי לקנות אותה ביום 0. למה?

    <div class="explorer" data-kind="capgain" data-mode="short"></div>

    #### הקוד { .sol-code }

    הגרסה הפשוטה, ישר מההגדרה :

    === "Python"
        ```python title="best_return_short" linenums="1" hl_lines="10 11"
        def best_return_short(prices: list[float], tax: float, rate: float) -> float:
            """Part b in O(n^3): bought on day i, sold with a short on day m, covered on day j."""
            cash = [1]
            for j in range(1, len(prices)):
                best = cash[j - 1] * (1 + rate)
                for i in range(j):
                    share = prices[i] + after_tax(prices[j] - prices[i], tax)
                    for m in range(i + 1, j):                                  # (1)!
                        own = prices[i] + after_tax(prices[m] - prices[i], tax)
                        short = after_tax(prices[m] - prices[j], tax)          # (2)!
                        share = max(share, own * (1 + rate) ** (j - m) + short)
                    best = max(best, cash[i] * share / prices[i])
                cash.append(best)
            return cash[-1] - 1
        ```

        1. ‏`i + 1` ולא `i` : צריך להחזיק במניות לפחות יום אחד.
        2. רווח השורט, בלי ריבית : הכסף מהמניות המושאלות נעול.

    === "SystemVerilog"
        ```systemverilog title="function best_return_short" linenums="1" hl_lines="11 12 13"
        // Part b in O(n^3): bought on day i, sold with a short on day m, covered on day j.
        function automatic real best_return_short(int prices[$], real tax, real rate);
          real cash[$] = '{1.0};
          real best, share, own, both;
          for (int j = 1; j < prices.size(); j++) begin
            best = cash[j - 1] * (1.0 + rate);
            for (int i = 0; i < j; i++) begin
              share = prices[i] + after_tax(real'(prices[j] - prices[i]), tax);
              for (int m = i + 1; m < j; m++) begin                             // (1)!
                own  = prices[i] + after_tax(real'(prices[m] - prices[i]), tax);
                both = own * (1.0 + rate) ** (j - m)
                     + after_tax(real'(prices[m] - prices[j]), tax);            // (2)!
                if (both > share) share = both;
              end
              if (cash[i] * share / prices[i] > best) best = cash[i] * share / prices[i];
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
        ```python title="best_return_short_fast" linenums="1" hl_lines="17 18 19 20 21"
        def value(day: tuple[float, float], growth: float) -> float:
            """What a sell day (a, b) is worth now, before the price of the cover."""
            return day[0] * growth + day[1]


        def best_return_short_fast(prices: list[float], tax: float, rate: float) -> float:
            """Part b in O(n^2): for every buy day i, a stack of the sell days that can still win."""
            n = len(prices)
            cash = [1] + [0] * (n - 1)
            for i in range(n):
                if i > 0:
                    cash[i] = max(cash[i], cash[i - 1] * (1 + rate))      # (1)!
                growth, days = 1, []
                for j in range(i + 1, n):
                    growth *= 1 + rate                                   # (2)!
                    own = share = prices[i] + after_tax(prices[j] - prices[i], tax)
                    while len(days) > 1 and value(days[-2], growth) >= value(days[-1], growth):
                        days.pop()                                       # (3)!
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
        ```systemverilog title="function best_return_short_fast" linenums="1" hl_lines="38 39 40 41 42"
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

        // Part b in O(n^2): for every buy day i, a stack of the sell days that can still win.
        function automatic real best_return_short_fast(int prices[$], real tax, real rate);
          real  cash[$], own, share, growth;
          day_t days[$], today;
          int   n = prices.size();
          foreach (prices[k]) cash.push_back(k == 0 ? 1.0 : 0.0);
          for (int i = 0; i < n; i++) begin
            if (i > 0 && cash[i - 1] * (1.0 + rate) > cash[i])
              cash[i] = cash[i - 1] * (1.0 + rate);                                   // (4)!
            growth = 1.0;
            days.delete();
            for (int j = i + 1; j < n; j++) begin
              growth = growth * (1.0 + rate);
              own    = prices[i] + after_tax(real'(prices[j] - prices[i]), tax);
              share  = own;
              while (days.size() > 1 && value(days[days.size() - 2], growth) >= value(days[$], growth))
                void'(days.pop_back());                                               // (5)!
              if (days.size() > 0 && value(days[$], growth) - (1.0 - tax) * prices[j] > share)
                share = value(days[$], growth) - (1.0 - tax) * prices[j];
              if (cash[i] * share / prices[i] > cash[j]) cash[j] = cash[i] * share / prices[i];
              today.a = own / growth;
              today.b = (1.0 - tax) * prices[j];
              push_day(days, today, growth);
            end
          end
          return n > 0 ? cash[$] - 1.0 : 0.0;
        endfunction
        ```

        1. היום החדש גם יקר יותר וגם צובר לפחות אותו דבר : הישן מיותר.
        2. היום החדש חלש כבר עכשיו, וצובר פחות : אין סיבה להכניס אותו.
        3. היום האמצעי יוצא אם הוא לא הטוב ביותר באף רגע, כי מי שמתחתיו עוקף את החדש לפניו.
        4. כל המכירות שמגיעות ליום i כבר נבדקו, ולכן מכאן `cash[i]` סופי.
        5. היום שמתחת לראש עקף אותו, והפער רק יגדל. הראש לא יחזור לנצח.

    #### למה זה נכון { .sol-proof }

    **הגרסה הפשוטה.** כל עוד השורט פתוח לא קונים, ולכן מיום הקנייה ועד שהכול שוב במזומן יש בדיוק שתי
    אפשרויות : לונג, או לונג ואחריו שורט. הטענה של סעיף א ממשיכה לעבוד, כי גם כאן התוצאה פרופורציונית
    ל-`cash[i]`.

    **הגרסה המהירה.** עבור יום קנייה קבוע, מניה שנמכרה ביום m שווה ביום j

    \[ own_m \cdot (1 + R)^{j - m} + (1 - S)\,p_m - (1 - S)\,p_j \]

    כאשר R היא הריבית ו-S הוא המס. האיבר האחרון זהה לכל ימי המכירה, ולכן משווים רק את שני הראשונים :

    - **יום m הוא קו ישר** במשתנה `growth`, הריבית שהצטברה מיום i. השיפוע הוא `a` והגובה הוא `b`.
    - **‏`growth` רק גדל.** אם קו עם שיפוע גדול יותר עקף את הראש, הוא יישאר מעליו, ומותר להוציא את הראש
      לתמיד.
    - **כל יום נכנס פעם אחת ויוצא לכל היותר פעם אחת,** ולכן העבודה לכל יום קנייה היא \( O(n) \).

    **ומה עם שורט מפסיד?** הנוסחה מחשיבה הפסד בשורט כקטן ממה שהוא באמת. זה לא משנה את התשובה : גם כך הוא גרוע
    ממכירה באותו יום והמתנה במזומן, והאפשרות הזו כבר נבדקת.

    #### סיבוכיות { .sol-cost }

    הגרסה הפשוטה לוקחת \( O(n^3) \), כי היא עוברת על כל השלשות של ימים. הגרסה המהירה לוקחת
    \( O(n^2) \) זמן ו-\( O(n) \) זיכרון, למערך ולמחסנית.

## נקודות חשובות ושאלות המשך

??? trap "מלכודת : למצוא את התוכנית הטובה ביותר בלי מס, ואז להוריד את המס"
    בדוגמה של סעיף א התוכנית הזו מוכרת ב-200 וקונה ב-196. לפני מס היא נותנת 209.2%, יותר מ-200% של
    ההחזקה. אחרי מס היא נותנת 147.1% בלבד, וההחזקה נותנת 150%.

??? trap "מלכודת : להוסיף מס לפתרון המוכר עם שני המצבים"
    הפתרון זוכר החזקה אחת, זו עם הכי הרבה מניות. במחירים `{100, 200, 196, 206}` הוא נשאר עם המניות של
    יום 0 ומקבל 79.5%. התשובה הנכונה היא 83.5% : למכור ב-200 ולקנות ב-196.

??? trap "מלכודת : בסעיף ב לוותר על כל מכירה בהפסד"
    במחירים `{100, 98, 60, 90}`, מס 25% וריבית 1%, קונים ב-100 ומוכרים ב-98 בהפסד, רק כדי שיהיה מותר לפתוח
    שורט עד 60. התשואה היא 75.3%, לעומת 40.3% בלי השורט.

??? followup "שאלות המשך"
    - **איך מחזירים גם את העסקאות עצמן?**

        ??? fu-answer "תשובה"
            שומרים ליד כל `cash[j]` את הבחירה שנתנה אותו : המתנה, או הימים i ו-m. בסוף הולכים אחורה מהיום
            האחרון, כמו ב[תת-הסדרה העולה הארוכה ביותר](../junior/0084-longest-increasing-subsequence.md).
            הזמן לא משתנה.

    - **אפשר לפתור את סעיף א מהר יותר מ-n²?**

        ??? fu-answer "תשובה"
            כן, ב-\( O(n \log n) \). כל יום קנייה הוא קו ישר במחיר המכירה, ובכל יום מחפשים את הקו הגבוה ביותר
            במחיר של היום. המחירים ידועים מראש, ולכן אפשר להשתמש בעץ Li Chao על המחירים הממוינים.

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
