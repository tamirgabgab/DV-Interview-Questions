---
id: 6
title: רווח מקסימלי ממניה – לונג או שורט
level: junior
difficulty: easy
kind: code
tags: [algorithms, python, systemverilog]
source: ""
added: 2026-10-15
---

## השאלה

נתון מערך `prices`, ובו `prices[i]` הוא המחיר של **מניה אחת** ביום \( i \). מותר לבצע
**עסקה אחת** : פעולה אחת ביום \( i \), ופעולה הפוכה ביום מאוחר יותר \( j > i \). יש שני סוגי
עסקאות :

- **לונג :** קונים ביום \( i \) ומוכרים ביום \( j \). מרוויחים כשהמחיר עולה.
- **שורט :** מוכרים ביום \( i \) וקונים בחזרה ביום \( j \). מרוויחים כשהמחיר יורד.

בסעיף א מחפשים את הרווח הגדול ביותר על מניה אחת. בסעיף ב, ההרחבה, יש סכום כסף מוגבל,
ומחפשים את העסקה שמשאירה הכי הרבה כסף בסוף.

**כל עסקה שנותנת את הרווח המקסימלי היא תשובה נכונה.** אם אין עסקה שמרוויחה, לא מבצעים עסקה.

??? interviewer "מה המראיין בודק"
    - **מהפשוט ליעיל :** להתחיל מפתרון שבודק את כל הזוגות, ואז לזהות איזו עבודה חוזרת
      על עצמה ומיותרת.
    - **מה זוכרים בין יום ליום :** לנסח במדויק מה ידוע אחרי כל יום, ולמה זה מספיק כדי
      להחליט על היום הבא.
    - **מקרי קצה :** מערך ריק, יום אחד, מחירים שרק יורדים, ועסקה "באותו יום".
    - **הרחבה בלי לכתוב מחדש :** מה מסעיף א ממשיך לעבוד כשנוספת מגבלת כסף, ומה חייבים
      לבדוק מחדש.
    - **איך בודקים :** איך משווים את הפתרון היעיל לפתרון הפשוט על הרבה קלטים אקראיים.

---

### סעיף א – העסקה הטובה ביותר, לונג או שורט

רווח הלונג הוא \( prices[j] - prices[i] \), ורווח השורט הוא \( prices[i] - prices[j] \).
מצאו את העסקה הטובה ביותר מבין כל עסקאות הלונג וכל עסקאות השורט, והחזירו את הרווח, את
סוג העסקה ואת שני הימים. אם אין עסקה שמרוויחה, החזירו רווח 0 ובלי ימים.

**דוגמה :** עבור `{5, 8, 3, 9, 2, 6}`, הלונג הטוב ביותר מרוויח 6 (קונים ב-3, מוכרים ב-9),
אבל השורט הטוב ביותר מרוויח 7 (מוכרים ב-9 ביום 3, קונים בחזרה ב-2 ביום 4). התשובה היא
**שורט, רווח 7, ימים 3 ו-4**.

??? tip "רמז 1"
    התחילו מלונג בלבד. אם מחליטים למכור ביום \( j \), באיזה יום הכי כדאי היה לקנות? צריך
    לבדוק את כל הימים שלפניו, או שמספיק לזכור משהו אחד?

??? tip "רמז 2"
    כתבו את הרווח של שורט בין הימים \( i \) ו-\( j \) ליד הרווח של לונג באותם ימים. מה
    הקשר ביניהם, ומה צריך לזכור בשביל השורט?

??? success "פתרון סעיף א"
    !!! answer "תשובה בקצרה"
        מעבר אחד על המערך : זוכרים את **המינימום עד כה** בשביל הלונג ואת **המקסימום עד כה**
        בשביל השורט, ובכל יום בודקים כמה מרוויחה עסקה שנסגרת היום. בסוף מחזירים את הטוב מבין
        השניים. עבור הדוגמה : **שורט ברווח 7, ימים 3 ו-4**. זמן \( O(n) \), זיכרון \( O(1) \).

    <!-- cost: זמן \( O(n) \) | זיכרון \( O(1) \) -->

    #### הרעיון { .sol-idea }

    **קודם לונג בלבד.** אם מוכרים ביום \( j \), הקנייה הכי טובה היא במחיר **הנמוך ביותר
    שהיה עד אז**. לכן לא צריך לבדוק את כל הזוגות : מספיק לזכור את המינימום עד כה ואת היום שבו
    הוא הופיע.

    **ועכשיו שורט.** רווח השורט בין \( i \) ל-\( j \) הוא בדיוק מינוס רווח הלונג באותם ימים.
    לכן הכול מתהפך : הכי טוב למכור במחיר **הגבוה ביותר** שהיה עד אז, וזוכרים את המקסימום עד
    כה. שני החישובים חיים באותה לולאה.

    #### השלבים { .sol-steps }

    <div class="steps" markdown>

    1. **לאתחל שני מועמדים :** לונג עם המינימום עד כה, ושורט עם המקסימום עד כה. שניהם
       מתחילים ממחיר היום הראשון, עם רווח 0.
    2. **לכל יום, לבדוק את שניהם :** מחיר היום פחות המינימום הוא רווח הלונג האפשרי היום,
       והמקסימום פחות מחיר היום הוא רווח השורט האפשרי היום. כל אחד מהם משווים לטוב ביותר
       מסוגו.
    3. **ורק אז לעדכן :** את המינימום ואת המקסימום לפי מחיר היום.
    4. **לבחור בסוף :** אם השורט הטוב יותר מהלונג מחזירים אותו; אחרת, אם הלונג חיובי,
       מחזירים אותו; אחרת "אין עסקה".

    </div>

    #### הקוד { .sol-code }

    **פתרון לא יעיל, \( O(n^2) \).** לכל זוג ימים \( i < j \) מחשבים גם את רווח הלונג וגם
    את רווח השורט :

    === "Python"
        ```python title="max_profit_brute" hl_lines="6 7"
        def max_profit_brute(prices):
            best, kind, first, second = 0, None, None, None

            for i in range(len(prices)):
                for j in range(i + 1, len(prices)):
                    long_profit = prices[j] - prices[i]     # buy at i, sell at j
                    short_profit = prices[i] - prices[j]    # sell at i, buy back at j (1)

                    if long_profit > best:
                        best, kind, first, second = long_profit, "long", i, j
                    if short_profit > best:   # (2)!
                        best, kind, first, second = short_profit, "short", i, j

            return best, kind, first, second
        ```

        1. אותו זוג ימים בסימן הפוך.
        2. ההשוואה החדה אחרי בדיקת הלונג : בתיקו בין לונג לשורט מוחזר הלונג.

    === "SystemVerilog"
        ```systemverilog title="function max_profit_brute" linenums="1" hl_lines="14 15"
        typedef struct {
          int    profit;
          string kind;      // "long", "short", or "" when no trade makes a profit
          int    open_i;    // day of the first trade  (-1 when there is no trade)
          int    close_i;   // day of the second trade (-1 when there is no trade)
        } trade_t;

        function automatic trade_t max_profit_brute(int prices[$]);
          trade_t best = '{0, "", -1, -1};
          int     long_profit, short_profit;

          for (int i = 0; i < prices.size(); i++)
            for (int j = i + 1; j < prices.size(); j++) begin
              long_profit  = prices[j] - prices[i];   // buy at i, sell at j
              short_profit = prices[i] - prices[j];   // sell at i, buy back at j (1)

              if (long_profit > best.profit)
                best = '{long_profit, "long", i, j};
              if (short_profit > best.profit)   // (2)!
                best = '{short_profit, "short", i, j};
            end

          return best;
        endfunction
        ```

        1. אותו זוג ימים, סימן הפוך : בדיוק אחד מהשניים חיובי (או שניהם אפס), ולכן בכל זוג
           רק עסקה אחת יכולה להשתפר.
        2. הלונג נבדק קודם, וההשוואה חדה. לכן כשללונג ולשורט יש אותו רווח מקסימלי, מוחזר
           הלונג, בדיוק כמו בפתרון היעיל.

    **פתרון יעיל, \( O(n) \).** מעבר אחד, עם שני מועמדים שמתעדכנים באותה לולאה :

    - **בשביל הלונג :** זוכרים את **המינימום עד כה**, כי הכי טוב לקנות בזול ביותר.
    - **בשביל השורט :** זוכרים את **המקסימום עד כה**, כי הכי טוב למכור ביקר ביותר.

    בסוף מחזירים את הטוב מבין השניים :

    === "Python"
        ```python title="max_profit_fast" linenums="1" hl_lines="12 16"
        def max_profit_fast(prices):
            if len(prices) < 2:   # (1)!
                return 0, None, None, None

            min_p, min_i = prices[0], 0     # cheapest price so far  -> best day to open a long
            max_p, max_i = prices[0], 0     # highest price so far   -> best day to open a short

            long_best, long_open, long_close = 0, None, None
            short_best, short_open, short_close = 0, None, None

            for i, p in enumerate(prices):
                if p - min_p > long_best:
                    long_best = p - min_p
                    long_open, long_close = min_i, i

                if max_p - p > short_best:   # (2)!
                    short_best = max_p - p
                    short_open, short_close = max_i, i

                if p < min_p:   # (3)!
                    min_p, min_i = p, i
                if p > max_p:
                    max_p, max_i = p, i

            if short_best > long_best:   # (4)!
                return short_best, "short", short_open, short_close
            if long_best > 0:
                return long_best, "long", long_open, long_close
            return 0, None, None, None
        ```

        1. עם פחות משני מחירים אין עסקה אפשרית.
        2. תמונת ראי של בדיקת הלונג, עם המקסימום של הימים הקודמים.
        3. העדכונים באים אחרי שתי הבדיקות, בהשוואות חדות.
        4. בתיקו מוחזר הלונג; לונג ברווח 0 הוא "אין עסקה".

    === "SystemVerilog"
        ```systemverilog title="function max_profit_fast" linenums="1" hl_lines="13 19"
        function automatic trade_t max_profit_fast(int prices[$]);
          trade_t none = '{0, "", -1, -1};
          trade_t lng  = '{0, "long", -1, -1};
          trade_t sht  = '{0, "short", -1, -1};
          int     min_p, min_i;                 // cheapest price so far -> best day to open a long
          int     max_p, max_i;                 // highest price so far  -> best day to open a short

          if (prices.size() < 2) return none;   // (1)!
          min_p = prices[0];  min_i = 0;
          max_p = prices[0];  max_i = 0;

          foreach (prices[i]) begin
            if (prices[i] - min_p > lng.profit) begin
              lng.profit  = prices[i] - min_p;
              lng.open_i  = min_i;
              lng.close_i = i;
            end

            if (max_p - prices[i] > sht.profit) begin   // (2)!
              sht.profit  = max_p - prices[i];
              sht.open_i  = max_i;
              sht.close_i = i;
            end

            if (prices[i] < min_p) begin min_p = prices[i]; min_i = i; end   // (3)!
            if (prices[i] > max_p) begin max_p = prices[i]; max_i = i; end
          end

          if (sht.profit > lng.profit) return sht;   // (4)!
          if (lng.profit > 0)          return lng;
          return none;
        endfunction
        ```

        1. עסקה דורשת שני ימים שונים, ולכן עם פחות משני מחירים אין מה לבדוק. הבדיקה גם
           מגינה על הגישה ל-`prices[0]`.
        2. תמונת ראי של בדיקת הלונג : המקסימום של הימים **הקודמים** פחות מחיר היום. שני
           המועמדים נבדקים באותו יום, לפני כל עדכון.
        3. שני העדכונים אחרי שתי הבדיקות, בהשוואות חדות : `min_i` ו-`max_i` הם הימים
           **הראשונים** שבהם הופיעו הקיצונים.
        4. בחירה חדה : בתיקו בין שורט ללונג מוחזר הלונג, ואם גם הלונג ברווח 0 מוחזר "אין
           עסקה" עם ימים `-1`.

    #### למה זה נכון { .sol-proof }

    לכל יום סגירה \( j \), הלונג הטוב ביותר הוא \( prices[j] - \min_{i<j} prices[i] \) : כל קנייה
    אחרת לפני \( j \) יקרה יותר או שווה. באותה דרך השורט הטוב ביותר הוא
    \( \max_{i<j} prices[i] - prices[j] \). הלולאה בודקת את שני הערכים האלה בכל יום, ולכן היא לא
    מפספסת אף זוג.

    **המחשה על הדוגמה.** הקו האפור הוא מחיר המניה. הקו הכחול הוא **המינימום עד כה**, שמשמש
    את הלונג, והקו הכתום הוא **המקסימום עד כה**, שמשמש את השורט. המקטעים המודגשים הם העסקה
    הטובה ביותר מכל סוג. מעבר עם העכבר על נקודה מציג את המחיר.

    <!-- gen 0 -->

    <svg class="perf-chart" viewBox="0 0 640 300" role="img" aria-label="גרף מחירי המניה לפי יום, עם המינימום והמקסימום עד כה ועסקאות הלונג והשורט הטובות ביותר"><line class="grid" x1="44" x2="600" y1="260.0" y2="260.0"/><text class="tick" x="36" y="264.0" text-anchor="end">0</text><line class="grid" x1="44" x2="600" y1="212.0" y2="212.0"/><text class="tick" x="36" y="216.0" text-anchor="end">2</text><line class="grid" x1="44" x2="600" y1="164.0" y2="164.0"/><text class="tick" x="36" y="168.0" text-anchor="end">4</text><line class="grid" x1="44" x2="600" y1="116.0" y2="116.0"/><text class="tick" x="36" y="120.0" text-anchor="end">6</text><line class="grid" x1="44" x2="600" y1="68.0" y2="68.0"/><text class="tick" x="36" y="72.0" text-anchor="end">8</text><line class="grid" x1="44" x2="600" y1="20.0" y2="20.0"/><text class="tick" x="36" y="24.0" text-anchor="end">10</text><text class="tick" x="44.0" y="286" text-anchor="middle" direction="rtl">יום 0</text><text class="tick" x="155.2" y="286" text-anchor="middle" direction="rtl">יום 1</text><text class="tick" x="266.4" y="286" text-anchor="middle" direction="rtl">יום 2</text><text class="tick" x="377.6" y="286" text-anchor="middle" direction="rtl">יום 3</text><text class="tick" x="488.8" y="286" text-anchor="middle" direction="rtl">יום 4</text><text class="tick" x="600.0" y="286" text-anchor="middle" direction="rtl">יום 5</text><path class="s1-line" d="M44.0,140.0 H155.2 V140.0 H266.4 V188.0 H377.6 V188.0 H488.8 V212.0 H600.0 V212.0" fill="none" stroke-width="2"/><path class="s2-line" d="M44.0,140.0 H155.2 V68.0 H266.4 V68.0 H377.6 V44.0 H488.8 V44.0 H600.0 V44.0" fill="none" stroke-width="2"/><line class="s1-line" x1="266.4" y1="188.0" x2="377.6" y2="44.0" stroke-width="8" opacity="0.35"/><line class="s2-line" x1="377.6" y1="44.0" x2="488.8" y2="212.0" stroke-width="8" opacity="0.35"/><polyline class="ink-line" points="44.0,140.0 155.2,68.0 266.4,188.0 377.6,44.0 488.8,212.0 600.0,116.0" fill="none" stroke-width="2"/><circle class="ink-dot" cx="44.0" cy="140.0" r="5"><title>יום 0 : מחיר 5</title></circle><text class="legend" x="44.0" y="160.0" text-anchor="middle" style="font-size:12px">5</text><circle class="ink-dot" cx="155.2" cy="68.0" r="5"><title>יום 1 : מחיר 8</title></circle><text class="legend" x="155.2" y="57.0" text-anchor="middle" style="font-size:12px">8</text><circle class="ink-dot" cx="266.4" cy="188.0" r="5"><title>יום 2 : מחיר 3</title></circle><text class="legend" x="266.4" y="208.0" text-anchor="middle" style="font-size:12px">3</text><circle class="ink-dot" cx="377.6" cy="44.0" r="5"><title>יום 3 : מחיר 9</title></circle><text class="legend" x="377.6" y="33.0" text-anchor="middle" style="font-size:12px">9</text><circle class="ink-dot" cx="488.8" cy="212.0" r="5"><title>יום 4 : מחיר 2</title></circle><text class="legend" x="488.8" y="232.0" text-anchor="middle" style="font-size:12px">2</text><circle class="ink-dot" cx="600.0" cy="116.0" r="5"><title>יום 5 : מחיר 6</title></circle><text class="legend" x="600.0" y="105.0" text-anchor="middle" style="font-size:12px">6</text><text class="legend" x="310.0" y="120.8" text-anchor="end">long +6</text><text class="legend" x="445.2" y="120.8" text-anchor="start">short +7 ✓</text></svg>

    <!-- /gen -->

    <!-- gen 1 -->

    <span class="viz-legend"><span><i class="ink"></i>מחיר המניה</span><span><i class="s1"></i>המינימום עד כה (לונג)</span><span><i class="s2"></i>המקסימום עד כה (שורט)</span></span>

    <!-- /gen -->

    **מעקב אחרי הלולאה.** בכל יום מחשבים את הרווח האפשרי מול המינימום והמקסימום של הימים
    **הקודמים**, ורק אחר כך מעדכנים אותם. ✅ מסמן שיפור :

    | יום | מחיר | לונג היום (מחיר פחות מינימום) | הלונג הטוב | שורט היום (מקסימום פחות מחיר) | השורט הטוב | מינימום אחרי היום | מקסימום אחרי היום |
    |:-:|:-:|:-:|:-:|:-:|:-:|:-:|:-:|
    | 0 | 5 | 0 | 0 | 0 | 0 | 5 (יום 0) | 5 (יום 0) |
    | 1 | 8 | 3 ✅ | 3, ימים 0 ו-1 | ‎-3 | 0 | 5 (יום 0) | 8 (יום 1) |
    | 2 | 3 | ‎-2 | 3, ימים 0 ו-1 | 5 ✅ | 5, ימים 1 ו-2 | 3 (יום 2) | 8 (יום 1) |
    | 3 | 9 | 6 ✅ | 6, ימים 2 ו-3 | ‎-1 | 5, ימים 1 ו-2 | 3 (יום 2) | 9 (יום 3) |
    | 4 | 2 | ‎-1 | 6, ימים 2 ו-3 | 7 ✅ | 7, ימים 3 ו-4 | 2 (יום 4) | 9 (יום 3) |
    | 5 | 6 | 4 | 6, ימים 2 ו-3 | 3 | 7, ימים 3 ו-4 | 2 (יום 4) | 9 (יום 3) |

    בסוף, השורט (7) גדול מהלונג (6), ולכן התשובה היא **שורט ברווח 7, ימים 3 ו-4**.

    **האם הסדר בתוך הלולאה חשוב?** בקוד הזה לא. אילו היינו מעדכנים את המינימום **לפני**
    הבדיקה, ביום שמחירו מינימום חדש הרווח מול עצמו היה 0, וההשוואה החדה `>` לא הייתה שומרת
    אותו. הסדר נעשה הכרחי כשרווח 0 יכול לנצח, למשל כשחייבים לבצע עסקה גם אם היא מפסידה
    (בשאלות ההמשך), ולכן כדאי לכתוב "קודם בדיקה, אחר כך עדכון" מלכתחילה.

    **נסו בעצמכם.** התיבה מוסיפה על האיור והטבלה מחירים משלכם ושני מקרי מלכודת. לחצו על
    "תיקו" (המחירים `1 5 1`) ועברו לסוף : הלונג והשורט מרוויחים 4 כל אחד, והתשובה היא
    הלונג, כי השורט מנצח רק כשהוא גדול **ממש**. עכשיו שנו את יום 0 ל-2, ונחשו מי מנצח לפני
    שאתם מריצים. ב"שפל מאוחר" (`3 9 1 2`) בדקו : ההפרש בין המקסימום למינימום של כל המערך,
    8, הוא רווח של לונג או של שורט?

    <div class="explorer" data-kind="stock"></div>

    #### סיבוכיות { .sol-cost }

    | | פתרון לא יעיל | פתרון יעיל |
    |-|---------------|------------|
    | זמן | ‏\( O(n^2) \) : כל הזוגות | ‏\( O(n) \) : מעבר אחד |
    | זיכרון נוסף | ‏\( O(1) \) | ‏\( O(1) \) : ארבעה משתנים |
    | עבור מיליון ימים | כ-\( 5 \cdot 10^{11} \) זוגות | מיליון צעדים |

    הפתרון היעיל עושה לכל יום עבודה קבועה : שתי בדיקות ושני עדכונים, ולכן הזמן ליניארי.

    !!! note "הקשר ל-DV"
        זה בדיוק המבנה של **reference model** טוב : הפתרון הלא יעיל פשוט מספיק כדי שיהיה קל
        לסמוך עליו, והפתרון היעיל הוא "ה-DUT". מריצים את שניהם על הרבה קלטים אקראיים ומשווים
        את הרווח, וכך נבדקה גם הגרסה שבעמוד הזה.

---

### סעיף ב – הרחבה : כמה כסף יש לי באמת

בסעיף א כל עסקה הייתה על מניה אחת. עכשיו מוסיפים לפונקציה שני סכומי כסף, והם קובעים מה
אפשר לעשות :

- **שווי המניות, `stock_value` :** הכסף שכבר מושקע במניה, לפי המחיר ביום 0. ממנו יוצא כמה
  מניות יש לכם, וזה גם המקסימום שאפשר למכור בשורט : אי אפשר למכור מניות שאין.
- **התקציב, `budget` :** הסכום הגדול ביותר שאתם מוכנים להוציא על קניית מניות נוספות. בלונג
  אפשר לקנות רק מה שהסכום הזה מספיק לו.

הכללים :

- **עסקה אחת :** לונג אחד או שורט אחד, כמו בסעיף א, אבל בכל כמות שהכסף מאפשר.
- **מניות שלמות בלבד :** מספר המניות מעוגל למטה, והעודף נשאר במזומן.
- **בשורט קונים בחזרה** את אותו מספר מניות שמכרתם.
- **ברוטו :** בלי עמלות ובלי מס.

החזירו את **הסכום ההתחלתי** (שווי המניות ועוד התקציב), את **הסכום הסופי** (המזומן ועוד שווי
המניות לפי המחיר ביום האחרון), את **הרווח** (הסופי פחות ההתחלתי), ואת העסקה : הסוג, הימים
והכמות.

**דוגמה :** אותם מחירים, `{5, 8, 3, 9, 2, 6}`, עם מניות בשווי 50 ותקציב 40. יש 10 מניות,
והסכום ההתחלתי הוא 90. התשובה היא **לונג על 20 מניות, ימים 4 ו-5** : הסכום הסופי הוא 180,
והרווח 90. בסעיף א, על אותם מחירים, ניצח דווקא השורט.

??? tip "רמז 1"
    פרקו את הרווח לשני חלקים : מה היה קורה לכסף בלי שום עסקה, ומה העסקה מוסיפה. איזה מהם
    תלוי בבחירה שלכם?

??? tip "רמז 2"
    אם כבר בחרתם עסקה שמרוויחה, כמה מניות כדאי לשים עליה? עכשיו חזרו ללולאה של סעיף א, ובדקו
    איזה מספר צריך להשוות בכל יום.

??? success "פתרון סעיף ב"
    !!! answer "תשובה בקצרה"
        אותו מעבר אחד של סעיף א, אבל משווים **כסף** ולא רווח למניה : הלונג מרוויח את ההפרש כפול
        מספר המניות שהתקציב קונה במחיר המינימום, והשורט את ההפרש כפול מספר המניות שיש. לרווח
        העסקה מוסיפים את שינוי הערך של המניות שמחזיקים. עבור הדוגמה : **לונג על 20 מניות, רווח
        90, מ-90 ל-180**. זמן \( O(n) \), זיכרון \( O(1) \).

    <!-- cost: זמן \( O(n) \) | זיכרון \( O(1) \) -->

    #### הרעיון { .sol-idea }

    **שלושה דברים פשוטים :**

    - **ההחזקה לא משפיעה על הבחירה.** המניות שכבר יש משנות ערך מיום 0 ליום האחרון, וזה קורה
      בכל מקרה. לכן זה מספר קבוע שמוסיפים בסוף.
    - **עסקה שמרוויחה עושים בכל הכוח.** כל מניה נוספת מוסיפה את אותו רווח, ולכן קונים או מוכרים
      את הכמות הגדולה ביותר שמותרת.
    - **הכמות בשורט קבועה, ובלונג לא.** בשורט זה תמיד מספר המניות שיש. בלונג, ככל שהמחיר נמוך
      יותר, אותו תקציב קונה יותר מניות.

    #### השלבים { .sol-steps }

    <div class="steps" markdown>

    1. **לספור מניות :** שווי המניות חלקי `prices[0]`, מעוגל למטה.
    2. **לעבור על הימים כמו בסעיף א,** עם המינימום והמקסימום עד כה.
    3. **בכל יום לחשב כסף :** הלונג הוא התקציב חלקי המינימום, מעוגל למטה, כפול ההפרש. השורט
       הוא מספר המניות שיש כפול ההפרש. שומרים את הטוב מכל סוג, עם הימים והכמות.
    4. **לבחור :** את העסקה שמרוויחה יותר כסף. בתיקו, הלונג.
    5. **לסכם :** הסכום הסופי הוא ההתחלתי, ועוד שינוי הערך של המניות שמחזיקים, ועוד רווח העסקה.

    </div>

    #### הקוד { .sol-code }

    **פתרון לא יעיל.** בודקים כל זוג ימים, ובכל זוג גם **כל כמות** אפשרית. הוא לא מניח שכדאי
    להשתמש בכל הכסף, ולכן הוא מתאים לבדוק את הפתרון היעיל :

    === "Python"
        ```python title="best_plan_brute" linenums="1" hl_lines="21 26"
        from typing import NamedTuple

        class Plan(NamedTuple):
            start: int        # shares at prices[0] plus the budget
            final: int        # cash plus the shares at prices[-1]
            profit: int       # final - start, before fees and tax
            kind: str | None  # "long", "short", or None when no trade makes a profit
            open_i: int | None
            close_i: int | None
            qty: int          # shares traded

        def best_plan_brute(prices, stock_value, budget):
            start = stock_value + budget
            if not prices:
                return Plan(start, start, 0, None, None, None, 0)
            owned = stock_value // prices[0]   # (1)!
            hold = owned * (prices[-1] - prices[0])
            best = Plan(start, start + hold, hold, None, None, None, 0)   # (2)!
            for i in range(len(prices)):
                for j in range(i + 1, len(prices)):
                    for qty in range(1, budget // prices[i] + 1):   # what the budget buys
                        total = hold + qty * (prices[j] - prices[i])
                        if total > best.profit:
                            best = Plan(start, start + total, total, "long", i, j, qty)
                    for qty in range(1, owned + 1):               # what there is to sell
                        total = hold + qty * (prices[i] - prices[j])
                        if total > best.profit:
                            best = Plan(start, start + total, total, "short", i, j, qty)
            return best
        ```

        1. חילוק שלם. העודף, `stock_value % prices[0]`, נשאר במזומן ולא משתנה.
        2. נקודת ההתחלה היא "בלי עסקה" : רק ההחזקה משנה ערך. עסקה נשמרת רק אם היא טובה **ממש**
           מזה.

    === "SystemVerilog"
        ```systemverilog title="function best_plan_brute" linenums="1" hl_lines="25 29"
        typedef struct {
          int    start_sum;   // shares at prices[0] plus the budget
          int    final_sum;   // cash plus the shares at the last price
          int    profit;      // final_sum - start_sum, before fees and tax
          string kind;        // "long", "short", or "" when no trade makes a profit
          int    open_i;      // -1 when there is no trade
          int    close_i;     // -1 when there is no trade
          int    qty;         // shares traded
        } plan_t;

        function automatic plan_t best_plan_brute(int prices[$], int stock_value, int budget);
          int    start_sum = stock_value + budget;
          plan_t best      = '{start_sum, start_sum, 0, "", -1, -1, 0};
          int    owned, hold, total;

          if (prices.size() == 0) return best;
          owned = stock_value / prices[0];   // (1)!
          hold  = owned * (prices[$] - prices[0]);
          best.final_sum = start_sum + hold;   // (2)!
          best.profit    = hold;

          for (int i = 0; i < prices.size(); i++)
            for (int j = i + 1; j < prices.size(); j++) begin
              for (int qty = 1; qty <= budget / prices[i]; qty++) begin   // what the budget buys
                total = hold + qty * (prices[j] - prices[i]);
                if (total > best.profit) best = '{start_sum, start_sum + total, total, "long", i, j, qty};
              end
              for (int qty = 1; qty <= owned; qty++) begin                // what there is to sell
                total = hold + qty * (prices[i] - prices[j]);
                if (total > best.profit) best = '{start_sum, start_sum + total, total, "short", i, j, qty};
              end
            end
          return best;
        endfunction
        ```

        1. חילוק של `int` ב-SystemVerilog מעגל למטה למספרים חיוביים, בדיוק מה שצריך.
        2. נקודת ההתחלה היא "בלי עסקה" : רק ההחזקה משנה ערך.

    **פתרון יעיל, \( O(n) \).** הלולאה של סעיף א, עם כמות וכסף :

    === "Python"
        ```python title="best_plan_fast" linenums="1" hl_lines="13 14 16"
        def best_plan_fast(prices, stock_value, budget):
            start = stock_value + budget
            if not prices:
                return Plan(start, start, 0, None, None, None, 0)

            owned = stock_value // prices[0]
            lng = (0, None, None, None, 0)      # gain, kind, open day, close day, shares
            sht = (0, None, None, None, 0)
            min_p, min_i = prices[0], 0         # cheapest price so far
            max_p, max_i = prices[0], 0         # highest price so far

            for i, p in enumerate(prices):
                qty = budget // min_p   # (1)!
                if qty * (p - min_p) > lng[0]:
                    lng = (qty * (p - min_p), "long", min_i, i, qty)
                if owned * (max_p - p) > sht[0]:   # (2)!
                    sht = (owned * (max_p - p), "short", max_i, i, owned)
                if p < min_p:
                    min_p, min_i = p, i
                if p > max_p:
                    max_p, max_i = p, i

            gain, kind, first, second, qty = sht if sht[0] > lng[0] else lng
            hold = owned * (prices[-1] - prices[0])   # (3)!
            return Plan(start, start + hold + gain, hold + gain, kind, first, second, qty)
        ```

        1. כמה מניות התקציב קונה במחיר הנמוך ביותר עד כה. אם המחיר גבוה מהתקציב הכמות היא 0,
           והלונג לא נשמר.
        2. הכמות קבועה, ולכן השורט הטוב ביותר הוא אותו שורט של סעיף א, כפול `owned`.
        3. שינוי הערך של המניות שמחזיקים. הוא לא תלוי בעסקה שנבחרה.

    === "SystemVerilog"
        ```systemverilog title="function best_plan_fast" linenums="1" hl_lines="16 17 20"
        function automatic plan_t best_plan_fast(int prices[$], int stock_value, int budget);
          int     start_sum = stock_value + budget;
          trade_t lng = '{0, "", -1, -1};       // profit here is money, not per share
          trade_t sht = '{0, "", -1, -1};
          trade_t win;
          int     lng_qty = 0, owned, qty, hold;
          int     min_p, min_i, max_p, max_i;

          if (prices.size() == 0) return '{start_sum, start_sum, 0, "", -1, -1, 0};
          owned = stock_value / prices[0];
          hold  = owned * (prices[$] - prices[0]);   // (3)!
          min_p = prices[0];  min_i = 0;
          max_p = prices[0];  max_i = 0;

          foreach (prices[i]) begin
            qty = budget / min_p;   // (1)!
            if (qty * (prices[i] - min_p) > lng.profit) begin
              lng = '{qty * (prices[i] - min_p), "long", min_i, i};  lng_qty = qty;
            end
            if (owned * (max_p - prices[i]) > sht.profit)   // (2)!
              sht = '{owned * (max_p - prices[i]), "short", max_i, i};
            if (prices[i] < min_p) begin min_p = prices[i]; min_i = i; end
            if (prices[i] > max_p) begin max_p = prices[i]; max_i = i; end
          end

          win = lng;
          qty = lng_qty;
          if (sht.profit > lng.profit) begin win = sht; qty = owned; end
          return '{start_sum, start_sum + hold + win.profit, hold + win.profit,
                   win.kind, win.open_i, win.close_i, qty};
        endfunction
        ```

        1. כמה מניות התקציב קונה במחיר הנמוך ביותר עד כה; 0 אם הוא לא מספיק למניה אחת.
        2. הכמות קבועה, ולכן השורט הטוב ביותר הוא אותו שורט של סעיף א, כפול `owned`.
        3. שינוי הערך של המניות שמחזיקים. הוא לא תלוי בעסקה שנבחרה.

    #### למה זה נכון { .sol-proof }

    **הרווח מתפרק לשניים.** נסמן ב-\( n \) את מספר המניות שיש. אחרי כל עסקה חוזרים להחזיק
    בדיוק \( n \) מניות : בלונג מוכרים את מה שקנינו, ובשורט קונים בחזרה את מה שמכרנו. לכן :

    \[
    \text{profit} = \underbrace{n \cdot (p_{last} - p_0)}_{\text{holding}} + \underbrace{q \cdot (\pm(p_j - p_i))}_{\text{trade}}
    \]

    החלק הראשון קבוע, ומספיק למצוא את העסקה שמרוויחה הכי הרבה כסף.

    **למה הלונג עדיין קונה במינימום?** מחיר קנייה נמוך יותר עוזר פעמיים : ההפרש עד המכירה גדל,
    והתקציב קונה לפחות אותו מספר מניות. לכן לכל יום מכירה הקנייה הטובה ביותר היא במינימום עד
    כה, גם עם העיגול למטה.

    **מעקב על הדוגמה.** שווי המניות 50 והתקציב 40, ולכן יש 10 מניות. ✅ מסמן שיפור :

    | יום | מחיר | מינימום קודם | מניות בתקציב | לונג היום | שורט היום |
    |:-:|:-:|:-:|:-:|:-:|:-:|
    | 0 | 5 | 5 | 8 | 0 | 0 |
    | 1 | 8 | 5 | 8 | <span dir="ltr">8 × 3 = 24</span> ✅ | ‎-30 |
    | 2 | 3 | 5 | 8 | ‎-16 | <span dir="ltr">10 × 5 = 50</span> ✅ |
    | 3 | 9 | 3 | 13 | <span dir="ltr">13 × 6 = 78</span> ✅ | ‎-10 |
    | 4 | 2 | 3 | 13 | ‎-13 | <span dir="ltr">10 × 7 = 70</span> ✅ |
    | 5 | 6 | 2 | 20 | <span dir="ltr">20 × 4 = 80</span> ✅ | 30 |

    השורט מרוויח יותר **למניה**, 7, אבל יש רק 10 מניות למכור. גם הלונג של סעיף א, ימים 2 ו-3,
    לא מנצח : ב-40 קונים רק 13 מניות במחיר 3, ונשאר עודף 1. הלונג של ימים 4 ו-5 קונה 20 מניות
    ומרוויח 80.

    **החשבון המלא, יום אחרי יום.** כך בודקים שהסכום הסופי באמת 180 :

    | מתי | מניות | מזומן | שווי המניות | סך הכול |
    |:-:|:-:|:-:|:-:|:-:|
    | יום 0, ההתחלה | 10 | 40 | <span dir="ltr">10 × 5 = 50</span> | 90 |
    | יום 4, אחרי הקנייה | 30 | 0 | <span dir="ltr">30 × 2 = 60</span> | 60 |
    | יום 5, אחרי המכירה | 10 | 120 | <span dir="ltr">10 × 6 = 60</span> | **180** |

    הרווח הוא 90, ההפרש בין 180 ל-90. מתוכו 10 באים מהמניות שהחזקנו, כי המחיר עלה מ-5 ל-6,
    ו-80 מהעסקה.

    **תכונה שכדאי לבדוק :** הרווח אף פעם לא שלילי. אם המחיר ירד מיום 0 ליום האחרון, שורט על כל
    המניות באותם ימים מחזיר בדיוק את מה שההחזקה הפסידה. זו בדיקה פשוטה וטובה ל-testbench,
    והיא לא תלויה בפתרון.

    **נסו בעצמכם.** התיבה היא אותה סריקה, בכסף. התחילו מ"דוגמת העמוד" ועברו לסוף : הלונג
    מנצח. עכשיו הורידו את התקציב מ-40 ל-30, ונחשו מי מנצח לפני שאתם מריצים שוב.

    <div class="explorer" data-kind="stock" data-mode="money"></div>

    #### סיבוכיות { .sol-cost }

    - **הפתרון היעיל :** ‏\( O(n) \) זמן ו-\( O(1) \) זיכרון, כמו בסעיף א. נוספו רק חילוק וכפל בכל
      יום.
    - **הפתרון הלא יעיל :** לכל אחד מ-\( n(n-1)/2 \) הזוגות עוברים על כל הכמויות, ולכן הזמן גדל
      גם עם הכסף ולא רק עם מספר הימים.

## נקודות חשובות ושאלות המשך

??? trap "מלכודת : מקסימום פחות מינימום"
    הרווח של הלונג הוא **לא** המחיר הגבוה ביותר פחות הנמוך ביותר במערך : הקנייה חייבת
    לבוא **לפני** המכירה. עבור `{9, 1}` ההפרש הוא 8, אבל אין לונג שמרוויח (זה דווקא
    שורט מצוין). לכן זוכרים את המינימום **עד כה**, ולא את המינימום של כל המערך.

??? trap "מלכודת : כמה זוגות ימים עם אותו רווח"
    כשיש כמה עסקאות עם אותו רווח מקסימלי, שתי הפונקציות עשויות להחזיר **זוג ימים שונה**,
    אבל תמיד את **אותו רווח**. הפונקציה הלא יעילה מחזירה את הזוג הראשון לפי הסדר
    \( (i, j) \). הפונקציה היעילה נצמדת למינימום או למקסימום **הראשונים** שהופיעו, כי
    העדכון מתבצע רק כשיש ערך קטן או גדול **ממש**. אם ללונג ולשורט יש אותו רווח, היא מעדיפה
    לונג. לכן בבדיקה אוטומטית משווים את הרווח, ובודקים שהימים שהוחזרו באמת נותנים אותו.

??? trap "מלכודת : לבחור לפי הרווח למניה, ולהכפיל בסוף"
    בסעיף ב לא מספיק לקחת את הלונג של סעיף א ולהכפיל בכמות. עבור `{4, 8, 2, 5}` עם תקציב 20,
    הלונג הטוב ביותר למניה הוא מ-4 ל-8, רווח 4 : קונים 5 מניות ומרוויחים 20. אבל מ-2 ל-5, רווח 3
    למניה, קונים 10 מניות ומרוויחים 30. לכן את הכמות מכפילים **בתוך** ההשוואה, בכל יום.

??? followup "שאלות המשך"
    - **חייבים לבצע עסקה :** בסעיף א מחזירים "אין עסקה" כשהמחירים רק יורדים. מה משתנה אם
      חייבים לקנות ולמכור פעם אחת, גם בהפסד?

        ??? fu-answer "תשובה"
            הטוב ביותר מתחיל מ-\( prices[1] - prices[0] \) ולא מ-0, והלולאה מתחילה מיום 1.
            כאן הסדר קובע : אם מעדכנים את המינימום לפני הבדיקה, ביום שמחירו מינימום חדש נוצרת
            "עסקה" באותו יום ברווח 0, שגדולה מכל הפסד, וההשוואה החדה כבר לא מונעת אותה. עבור
            `{9, 7, 4, 1}` התשובה היא \( -2 \) (ימים 0 ו-1), והסדר ההפוך מחזיר רווח 0, קנייה ומכירה ביום 1.

    - **הרבה עסקאות :** אם מותר לבצע כמה עסקאות לונג שאינן חופפות, מה הרווח המקסימלי?

        ??? fu-answer "תשובה"
            סוכמים את כל העליות בין יום ליום, \( \sum \max(0, p_{i+1} - p_i) \), ב-\( O(n) \) : כל
            עסקה היא סכום של שינויים יומיים, ולכן כדאי לקחת בדיוק את החיוביים. בדוגמה
            <span dir="ltr">3 + 6 + 4 = 13</span>.

    - **בדיוק \( k \) עסקאות :** איך מוצאים את הרווח המקסימלי עם \( k \) עסקאות לונג לכל
      היותר?

        ??? fu-answer "תשובה"
            תכנות דינמי : לכל \( t \le k \) שומרים את הרווח הטוב ביותר כשמחזיקים מניה בעסקה
            ה-\( t \), ואת הרווח הטוב ביותר אחרי \( t \) מכירות, ומעדכנים בכל יום. ‏\( O(nk) \)
            זמן ו-\( O(k) \) זיכרון; בדוגמה \( k = 1, 2, 3 \) נותנים 6, 10 ו-13.

    - **עמלה על כל עסקה :** מה משתנה כשמשלמים עמלה קבועה על כל עסקה?

        ??? fu-answer "תשובה"
            בעסקה אחת מחסירים את העמלה מהרווח הטוב ביותר, ואם הרווח אחרי העמלה לא חיובי לא
            מבצעים עסקה; בדוגמה עם עמלה 2 זה <span dir="ltr">7 − 2 = 5</span> (השורט של סעיף א).
            בכמה עסקאות לונג יש שני מצבים (מחזיקים או לא), והעמלה יורדת בכל מכירה; בדוגמה עם
            עמלה 2 הרווח הוא 7, משלוש עסקאות : <span dir="ltr">1 + 4 + 2</span>.

    - **גם לונג וגם שורט :** מה משתנה בסעיף ב אם מותר לבצע לונג אחד **וגם** שורט אחד?

        ??? fu-answer "תשובה"
            כמעט כלום : הלונג משתמש רק בתקציב, והשורט רק במניות שיש, ולכן אחד לא מגביל את השני.
            במקום לבחור את הטוב מבין השניים מחברים אותם. בדוגמה
            <span dir="ltr">80 + 70 = 150</span>, ועם 10 מההחזקה הרווח הוא 160.

    - **בלי לקנות בחזרה :** מה אם מותר למכור את המניות ופשוט להישאר עם הכסף?

        ??? fu-answer "תשובה"
            זה לא מוסיף אפשרות חדשה : הסכום הסופי זהה למכירה באותו יום וקנייה בחזרה ביום האחרון,
            כי אז המניות שוות בדיוק את מה ששילמנו עליהן. את העסקה הזאת הלולאה כבר בודקת.

    - **שברי מניות :** מה משתנה אם מותר לקנות גם חלק ממניה?

        ??? fu-answer "תשובה"
            רווח הלונג הוא התקציב כפול \( p_j / p_i - 1 \), ולכן בלונג קובע **היחס** בין המחירים ולא
            ההפרש. בדוגמה הלונג מ-3 ל-9 והלונג מ-2 ל-6 נעשים שווים, 80 כל אחד, כי שניהם מכפילים את
            הכסף פי 3. ההבדל ביניהם במניות שלמות, 78 מול 80, בא רק מהעיגול.
