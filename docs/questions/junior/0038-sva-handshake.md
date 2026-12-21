---
id: 38
title: SVA ללחיצת ידיים – req, ack ומה אסור ביניהם
level: junior
difficulty: medium
kind: dv
tags: [sva, assertions, systemverilog, python]
source: ""
added: 2026-10-21
---

## השאלה

בין שני בלוקים יש לחיצת ידיים פשוטה : המבקש מרים `req`, והמשיב עונה ב-`ack` למשך מחזור
אחד. חוזה הממשק, בשעון `clk` עם איפוס `rst_n` :

1. **‏`req` מחזיק :** מרגע ש-`req` עלה הוא נשאר גבוה עד המחזור שבו מגיע `ack` (כולל).
2. **‏`ack` בזמן :** ‏`ack` מגיע בין מחזור אחד לשלושה מחזורים אחרי העלייה של `req`.
3. **אין `ack` יתום :** ‏`ack` לא מופיע כש-`req` נמוך.
4. **עסקה אחת לכל `req` :** במחזור שאחרי `ack` ה-`req` יורד (עסקה חדשה מתחילה בעלייה
   חדשה).

באיור, החוזה כמכונת מצבים של הדגימות : כל מצב הוא הערכים של `req` ו-`ack` במחזור אחד.
חץ רציף הוא הדגימה הבאה שמותרת, וקו מקווקו נגמר ב-✗ עם מספר החוק שהדגימה הזו מפרה.

<!-- gen 0 -->

<svg class="figure" viewBox="0 0 494 272" style="max-width:30.9rem" role="img" aria-label="החוזה כמכונת מצבים של הדגימות. מעברים מותרים : IDLE ל-IDLE, IDLE ל-RISE, RISE ל-WAIT 1, WAIT 1 ל-WAIT 2, RISE ל-ACK, WAIT 1 ל-ACK, WAIT 2 ל-ACK, ACK ל-IDLE. מכל מצב המתנה, req שיורד מפר את חוק 1; WAIT 2 בלי ack, או req ו-ack שעולים יחד מ-IDLE, מפרים את חוק 2; ack בלי req מפר את חוק 3; req גבוה אחרי ACK מפר את חוק 4"><defs><marker id="fc38-arrow" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse"><path d="M0,0 L10,5 L0,10 Z" class="fc-head"/></marker></defs><rect class="fc-node" x="14" y="44" width="78" height="62" rx="8"/><text class="fc-t fc-b" x="53" y="64" text-anchor="middle">IDLE</text><text class="fc-sub" x="53" y="82" text-anchor="middle">req 0</text><text class="fc-sub" x="53" y="98" text-anchor="middle">ack 0</text><rect class="fc-node" x="126" y="44" width="78" height="62" rx="8"/><text class="fc-t fc-b" x="165" y="64" text-anchor="middle">RISE</text><text class="fc-sub" x="165" y="82" text-anchor="middle">req 1</text><text class="fc-sub" x="165" y="98" text-anchor="middle">ack 0</text><rect class="fc-node" x="238" y="44" width="78" height="62" rx="8"/><text class="fc-t fc-b" x="277" y="64" text-anchor="middle">WAIT 1</text><text class="fc-sub" x="277" y="82" text-anchor="middle">req 1</text><text class="fc-sub" x="277" y="98" text-anchor="middle">ack 0</text><rect class="fc-node" x="350" y="44" width="78" height="62" rx="8"/><text class="fc-t fc-b" x="389" y="64" text-anchor="middle">WAIT 2</text><text class="fc-sub" x="389" y="82" text-anchor="middle">req 1</text><text class="fc-sub" x="389" y="98" text-anchor="middle">ack 0</text><rect class="fc-node fc-ack" x="238" y="160" width="78" height="62" rx="8"/><text class="fc-t fc-b" x="277" y="180" text-anchor="middle">ACK</text><text class="fc-sub" x="277" y="198" text-anchor="middle">req 1</text><text class="fc-sub" x="277" y="214" text-anchor="middle">ack 1</text><path class="fc-move" d="M36,44 C32,10 74,10 70,43" marker-end="url(#fc38-arrow)"/><path class="fc-move" d="M92,75 L125,75" marker-end="url(#fc38-arrow)"/><path class="fc-move" d="M204,75 L237,75" marker-end="url(#fc38-arrow)"/><path class="fc-move" d="M316,75 L349,75" marker-end="url(#fc38-arrow)"/><path class="fc-move" d="M165,106 L250,159" marker-end="url(#fc38-arrow)"/><path class="fc-move" d="M277,106 L277,159" marker-end="url(#fc38-arrow)"/><path class="fc-move" d="M389,106 L304,159" marker-end="url(#fc38-arrow)"/><path class="fc-move" d="M238,191 L53,191 L53,107" marker-end="url(#fc38-arrow)"/><line class="fc-bad" x1="165.0" y1="44" x2="165.0" y2="20"/><line class="fc-x" x1="160.0" y1="15" x2="170.0" y2="25"/><line class="fc-x" x1="160.0" y1="25" x2="170.0" y2="15"/><circle class="fc-badge" cx="185.0" cy="18" r="10"/><text class="fc-t fc-b" x="185.0" y="23" text-anchor="middle">1</text><line class="fc-bad" x1="277.0" y1="44" x2="277.0" y2="20"/><line class="fc-x" x1="272.0" y1="15" x2="282.0" y2="25"/><line class="fc-x" x1="272.0" y1="25" x2="282.0" y2="15"/><circle class="fc-badge" cx="297.0" cy="18" r="10"/><text class="fc-t fc-b" x="297.0" y="23" text-anchor="middle">1</text><line class="fc-bad" x1="389.0" y1="44" x2="389.0" y2="20"/><line class="fc-x" x1="384.0" y1="15" x2="394.0" y2="25"/><line class="fc-x" x1="384.0" y1="25" x2="394.0" y2="15"/><circle class="fc-badge" cx="409.0" cy="18" r="10"/><text class="fc-t fc-b" x="409.0" y="23" text-anchor="middle">1</text><line class="fc-bad" x1="428" y1="75.0" x2="454" y2="75.0"/><line class="fc-x" x1="449" y1="70.0" x2="459" y2="80.0"/><line class="fc-x" x1="449" y1="80.0" x2="459" y2="70.0"/><circle class="fc-badge" cx="474" cy="75.0" r="10"/><text class="fc-t fc-b" x="474" y="80.0" text-anchor="middle">2</text><line class="fc-bad" x1="28" y1="106" x2="28" y2="136"/><line class="fc-x" x1="23" y1="131" x2="33" y2="141"/><line class="fc-x" x1="23" y1="141" x2="33" y2="131"/><circle class="fc-badge" cx="28" cy="160" r="10"/><text class="fc-t fc-b" x="28" y="165" text-anchor="middle">3</text><line class="fc-bad" x1="78" y1="106" x2="78" y2="136"/><line class="fc-x" x1="73" y1="131" x2="83" y2="141"/><line class="fc-x" x1="73" y1="141" x2="83" y2="131"/><circle class="fc-badge" cx="78" cy="160" r="10"/><text class="fc-t fc-b" x="78" y="165" text-anchor="middle">2</text><line class="fc-bad" x1="316" y1="191.0" x2="342" y2="191.0"/><line class="fc-x" x1="337" y1="186.0" x2="347" y2="196.0"/><line class="fc-x" x1="337" y1="196.0" x2="347" y2="186.0"/><circle class="fc-badge" cx="362" cy="191.0" r="10"/><text class="fc-t fc-b" x="362" y="196.0" text-anchor="middle">4</text><line class="fc-bad" x1="277.0" y1="222" x2="277.0" y2="246"/><line class="fc-x" x1="272.0" y1="241" x2="282.0" y2="251"/><line class="fc-x" x1="272.0" y1="251" x2="282.0" y2="241"/><circle class="fc-badge" cx="299.0" cy="246" r="10"/><text class="fc-t fc-b" x="299.0" y="251" text-anchor="middle">3</text></svg>

<span class="viz-legend"><span><i class="fc-key-move"></i>הדגימה הבאה מותרת</span><span><i class="fc-key-bad"></i>דגימה אסורה, עם מספר החוק שהיא מפרה</span><span><i class="fc-key-ack"></i>מחזור של <code>ack</code></span></span>

<span class="viz-legend"><span>חוק 1 : <code>req</code> יורד לפני <code>ack</code></span><span>חוק 2 : <code>ack</code> כבר במחזור העלייה, או אין <code>ack</code> עד שלושה מחזורים אחריה</span><span>חוק 3 : <code>ack</code> כש-<code>req</code> נמוך</span><span>חוק 4 : <code>req</code> עדיין גבוה במחזור שאחרי <code>ack</code></span></span>

<!-- /gen -->

??? interviewer "מה המראיין בודק"
    - **סמנטיקה של SVA :** דגימה בשפת השעון, ההבדל בין implication חופפת ללא-חופפת, ומה
      "fails" אומר על property עם חלון זמן.
    - **תרגום חוזה לתכונות :** האם כל חוק הופך ל-property אחת ברורה, בלי לערבב חוקים
      ובלי assertions שתמיד עוברות.
    - **‏`disable iff` ואיפוס :** מה קורה ל-property שבאמצע חלון כשמגיע reset.
    - **אימות של ה-assertions :** assertion שאף פעם לא נכשל הוא חשוד. האם המועמד יודע
      להזריק הפרות ולצפות לכישלון, ואיך סופרים הפרות כדי להשוות למודל ייחוס.
    - **מה לא לבדוק :** חוק 2 לא אומר "‏`ack` מגיע בדיוק אחרי 3 מחזורים", וחוק 3 לא אומר
      "‏`req` גורר `ack`". מועמד טוב נזהר לא להמציא חוקים.

---

### סעיף א – כתבו את ה-assertions

כתבו ארבע concurrent assertions ב-SystemVerilog, אחת לכל חוק, בתוך מודול בודק שמקבל
את `clk`, `rst_n`, `req` ו-`ack`. הסבירו את הבחירה בין `|->` ל-`|=>`, מה עושה
`##[1:3]`, ומה `disable iff` נותן.

??? tip "רמז 1"
    כל חוק הוא "אם קרה X, אז Y" : X הוא האנטצדנט (לפני החץ), Y הקונסקוונט. השאלה
    היחידה היא **מתי** Y : באותו מחזור (‏`|->`), במחזור הבא (‏`|=>`) או בחלון (‏`##[m:n]`).

??? tip "רמז 2"
    את "מחזיק עד ה-`ack`" אפשר לכתוב כתנאי על שני מחזורים סמוכים, בלי `throughout` ובלי
    חזרות. מה צריך להיות נכון במחזור \( t \) כדי לדרוש משהו במחזור \( t + 1 \)?

??? success "פתרון סעיף א"
    !!! answer "תשובה בקצרה"
        ארבע properties בשעון `posedge clk`, כולן עם `disable iff (!rst_n)` :
        ‏`(req && !ack) |=> req` (חוק 1), ‏`$rose(req) |-> !ack ##[1:3] ack` (חוק 2),
        ‏`ack |-> req` (חוק 3), ‏`ack |=> !req` (חוק 4). ‏`|->` כשהתוצאה נבדקת באותו
        מחזור של התנאי, ‏`|=>` כשהיא נבדקת מהמחזור הבא, ו-`##[1:3]` פותח חלון של שלושה
        מחזורים שבו מספיק שה-`ack` יופיע פעם אחת.

    <!-- cost: ניסיונות עד 2 | פלופים 1 | שערים 1 -->

    #### הרעיון { .sol-idea }

    ‏SVA דוגם את כל האותות בכל עליית שעון ובודק **תכונה** על רצף הדגימות. כל חוק של החוזה
    הוא implication : אנטצדנט שמתאים לדגימה (או לרצף), וקונסקוונט שחייב להתקיים ביחס
    אליה בזמן. ‏`a |-> b` בודק את `b` באותה עלייה שבה `a` התאים; ‏`a |=> b` בעלייה הבאה;
    ‏`a |-> ##[1:3] b` מרוצה אם `b` נכון באחת משלוש עליות השעון הבאות. ‏`disable iff (!rst_n)`
    מבטל כל ניסיון שבאמצעו הגיע reset, כדי שחלון פתוח לא ייכשל בגלל האיפוס.

    #### השלבים { .sol-steps }

    <div class="steps" markdown>

    1. **חוק 1 כצעד :** "מחזיק עד `ack`" שקול ל-"בכל מחזור שבו `req` גבוה בלי `ack`, במחזור
       הבא `req` עדיין גבוה" : `(req && !ack) |=> req`. הפרה נספרת במחזור שבו `req` נפל.
    2. **חוק 2 כחלון :** האירוע הוא העלייה, `$rose(req)` (נמוך בדגימה הקודמת, גבוה
       בזו). באותה דגימה `!ack`, כי "מחזור אחד עד שלושה" אוסר `ack` במחזור העלייה. אחר כך
       `##[1:3] ack` : ‏`ack` באחת משלוש עליות השעון הבאות. ‏`ack` מוקדם נכשל מיד, וחלון בלי
       `ack` נכשל בשפה השלישית, ולכן הכישלון מדווח שלושה מחזורים אחרי העלייה.
    3. **חוק 3 חופף :** ‏`ack |-> req` : באותה דגימה שבה `ack` גבוה, גם `req` גבוה. אין
       כאן זמן, ולכן `|->` ולא `|=>`.
    4. **חוק 4 לא חופף :** ‏`ack |=> !req` : בשפה שאחרי `ack` ה-`req` כבר נמוך. בחוק הזה
       `|->` היה שגוי, כי באותה שפה של `ack` ה-`req` חייב להיות גבוה (חוק 3).
    5. **ספירה :** כל assertion מקבלת action block של `else` שסופר ומדפיס, כדי שהטסטבנץ'
       יוכל להשוות את מספר הכישלונות למודל הייחוס במקום לעצור בכישלון הראשון.

    </div>

    #### הקוד { .sol-code }

    המודול הבודק (checker) מצורף לממשק; `fails` הוא סך ההפרות, לכל חוק מונה משלו.
    מודל הייחוס ב-Python עובר על אותן דגימות ומחזיר את המחזורים של כל הפרה.

    === "Python"
        ```python title="check_handshake" linenums="1" hl_lines="10 14 18 20"
        def check_handshake(req: list[int], ack: list[int], max_wait: int = 3) -> dict[str, list[int]]:
            """The four rules on sampled values (index = clock cycle). Returns the cycles at
            which each rule is violated, the cycle at which the SVA reports the failure."""
            n = len(req)
            fails = {"hold": [], "late": [], "orphan": [], "drop": []}
            for t in range(n):
                prev_req = req[t - 1] if t else 0
                prev_ack = ack[t - 1] if t else 0
                if t and prev_req and not prev_ack and not req[t]:
                    fails["hold"].append(t)                           # (1)!
                if req[t] and not prev_req:                           # $rose(req)
                    window = ack[t + 1:t + 1 + max_wait]
                    if ack[t]:
                        fails["late"].append(t)                       # (2)!
                    elif len(window) == max_wait and not any(window):
                        fails["late"].append(t + max_wait)
                if ack[t] and not req[t]:
                    fails["orphan"].append(t)                         # (3)!
                if t and prev_ack and req[t]:
                    fails["drop"].append(t)                           # (4)!
            return fails
        ```

        1. ‏`req` היה גבוה בלי `ack` ונפל : ההפרה נרשמת במחזור הנפילה, כמו `|=>`.
        2. ‏`ack` כבר במחזור העלייה הוא מוקדם מדי, וההפרה נרשמת מיד, באותו מחזור. אחרת,
           אין `ack` באף אחד משלושת המחזורים שאחרי העלייה : ההפרה נרשמת בסוף החלון. חלון
           שנחתך בסוף הרצף לא נספר, כמו property שעדיין פתוחה בסוף הסימולציה.
        3. ‏`ack` בלי `req` באותה דגימה.
        4. ‏`req` עדיין גבוה במחזור שאחרי `ack`.

    === "SystemVerilog"
        ```systemverilog title="module handshake_checker" linenums="1" hl_lines="13 18 23 28"
        module handshake_checker #(int MAX_WAIT = 3) (
          input  logic clk,
          input  logic rst_n,
          input  logic req,
          input  logic ack,
          output int   fails
        );
          int fail_hold = 0, fail_late = 0, fail_orphan = 0, fail_drop = 0;
          assign fails = fail_hold + fail_late + fail_orphan + fail_drop;

          // 1. once req is high without ack, it is still high next cycle
          a_req_holds: assert property (@(posedge clk) disable iff (!rst_n)
            (req && !ack) |=> req)                                    // (1)!
            else begin fail_hold++; $display("%0t req dropped before ack", $time); end

          // 2. ack within 1..MAX_WAIT cycles after req rises
          a_ack_in_time: assert property (@(posedge clk) disable iff (!rst_n)
            $rose(req) |-> !ack ##[1:MAX_WAIT] ack)                   // (2)!
            else begin fail_late++; $display("%0t ack not 1..MAX_WAIT cycles after req rose", $time); end

          // 3. no ack without a request
          a_no_orphan_ack: assert property (@(posedge clk) disable iff (!rst_n)
            ack |-> req)                                              // (3)!
            else begin fail_orphan++; $display("%0t ack without req", $time); end

          // 4. the cycle after ack, req is low (one transaction per req pulse)
          a_req_drops: assert property (@(posedge clk) disable iff (!rst_n)
            ack |=> !req)                                             // (4)!
            else begin fail_drop++; $display("%0t req held after ack", $time); end
        endmodule
        ```

        1. ‏Implication לא חופפת : האנטצדנט בדגימה הזו, הקונסקוונט בדגימה הבאה. אם
           `req` ירד לפני `ack`, האנטצדנט התאים במחזור האחרון שבו הוא היה גבוה והקונסקוונט
           נכשל במחזור שאחריו.
        2. ‏`$rose(req)` משווה לדגימה הקודמת. ‏`!ack` נבדק באותה דגימה, ולכן `ack` במחזור
           העלייה נכשל מיד. ‏`##[1:MAX_WAIT] ack` הוא חלון : מספיק `ack` אחד בתוכו, והכישלון
           מדווח רק כשהחלון נסגר בלי `ack`.
        3. ‏Implication חופפת : שני האותות באותה דגימה.
        4. במחזור שאחרי `ack` ה-`req` נמוך. עם `|->` זה היה סותר את חוק 3.

    #### למה זה נכון { .sol-proof }

    **מה כל property באמת אומרת.** הרשימה שלמה ולא יתרה : חוק 1 מכסה כל מחזור של המתנה,
    חוק 2 את משך ההמתנה, חוק 3 את ה-`ack` הבודד, חוק 4 את הסיום. אין צורך ב-property
    "‏`req` גורר `ack`" כי חוק 2 כבר דורש אותו, ואין צורך ב-"‏`ack` מחזור אחד בלבד" כי
    `ack` שנמשך שני מחזורים מפר את חוק 4 (במחזור השני `req` עדיין גבוה לפי חוק 3) או
    את חוק 3. גם חוק 1 לא מיותר ליד חוק 2 : ב-`req 01011000` עם `ack 00001000` ה-`req`
    נופל במחזור 2 ועולה שוב, וה-`ack` של העלייה השנייה (מחזור 4) נמצא גם בחלון של
    הראשונה. רק חוק 1 נכשל, במחזור 2.

    **למה `disable iff`.** property עם חלון שנפתח לפני reset הייתה נכשלת בזמן האיפוס
    (‏`req` ו-`ack` מתאפסים ואין `ack` בחלון). ‏`disable iff (!rst_n)` זורק כל ניסיון פתוח
    ברגע שהאיפוס פעיל, ומתחיל לבדוק מחדש רק אחרי השחרור.

    **ניסיונות.** בכל שפת שעון כל property מתחילה **ניסיון** חדש. אם האנטצדנט לא מתאים,
    הניסיון עובר מיד באופן ריק (vacuous). אם הוא מתאים, הניסיון רץ על החלון שלו ונגמר
    ב-pass או ב-fail. כמה ניסיונות של אותה property יכולים לרוץ במקביל. התיבה הבאה מוסיפה
    לדיאגרמות מסלול לכל property : איפה האנטצדנט התאים, החלון של כל ניסיון ואיך הוא נגמר.
    נסו :

    - **‏`ack` מוקדם :** ב"עסקה תקינה" לחצו על `ack` במחזור 1. חוק 2 נכשל מיד, במחזור 1
      (נקודה בלי סוגר), וחוק 4 במחזור 2.
    - **תקלה אחת, שני ✗ :** ב"עסקה תקינה" לחצו על `req` במחזור 4. ‏`req` שנשאר גבוה מחזור
      אחד יותר מדי מפיל את חוק 4 במחזור 4, ואת חוק 1 במחזור 5, כשהוא נופל בלי `ack`.
    - **‏`ack` בזמן, חוק אחר :** ב"‏ack מאוחר" לחצו על `ack` במחזור 3. ה-✗ עובר מחוק 2 לחוק 4
      במחזור 4, כי `req` עדיין גבוה אחרי ה-`ack`.
    - **ניסיונות ריקים :** בטבלה של "עסקה תקינה" חוק 1 מתאים פעמיים, וחוקים 2 עד 4 פעם אחת
      כל אחד, מתוך 12 מחזורים. כל השאר vacuous, ולכן בודקים גם כיסוי (`cover`).

    <div class="explorer" data-kind="attempts" data-preset="late"></div>

    #### סיבוכיות { .sol-cost }

    בסימולציה : כל assertion מחזיקה לכל היותר כמה ניסיונות פתוחים בו-זמנית, זניח. בחוק 2 עד
    שניים : ניסיון פתוח ארבעה מחזורים, מהעלייה עד סוף החלון, ובין שתי עליות עוברים לפחות
    שני מחזורים, כי `req` יורד ביניהן. באופן כללי, כש-`MAX_WAIT` הוא \( w \), עד
    \( \lceil (w + 1) / 2 \rceil \). בסינתזה ל-FPGA או לאמולטור, חוק 2 הוא מונה קטן לכל
    ניסיון פתוח; חוקים 1 ו-4 הם שער ופלופ (הם מסתכלים על המחזור הקודם), וחוק 3 הוא שער
    בלבד.

---

### סעיף ב – ציירו ובדקו

ציירו דיאגרמת תזמון של עסקה תקינה ושל שלוש הפרות (‏`ack` מאוחר, ‏`req` שנופל לפני
`ack`, ‏`ack` יתום), וכתבו מודל ייחוס (ב-Python או בטסטבנץ') שעובר על רצף דגימות ומוצא
את אותן הפרות, כדי לבדוק את ה-assertions עצמן.

??? tip "רמז 1"
    ציירו קודם את העסקה התקינה, ואז שנו דבר אחד בכל פעם : אחרו את `ack`, הפילו את
    `req` מוקדם, הוסיפו `ack` בלי `req`.

??? tip "רמז 2"
    למודל הייחוס מספיק לזכור מתי `req` עלה ואם כבר הגיע `ack` : בכל מחזור בודקים את
    ארבעת החוקים מול הדגימה הנוכחית והקודמת. איך מדווחים כישלון של חוק 2 באותו מחזור
    שבו ה-SVA מדווח אותו?

??? success "פתרון סעיף ב"
    !!! answer "תשובה בקצרה"
        בעסקה תקינה `req` עולה, `ack` מגיע אחרי מחזור עד שלושה בעוד `req` גבוה, ו-`req`
        יורד מיד אחריו. ‏`ack` מאוחר מפר רק את חוק 2 (והכישלון מדווח שלושה מחזורים אחרי
        העלייה), ו-`ack` בלי `req` רק את חוק 3. ‏`req` שנופל לפני `ack` מפר את חוק 1, ובנוסף
        את חוק 2 אם אין `ack` בחלון (כמו בדיאגרמה), או את חוק 3 אם ה-`ack` מגיע אחרי הנפילה.
        מודל הייחוס מוצא את אותם מחזורים, והטסטבנץ' משווה את המונים.

    <!-- cost: זמן \( O(n \cdot \text{max_wait}) \) -->

    #### הרעיון { .sol-idea }

    בודקים assertions כמו שבודקים כל קוד : עם מקרים שאמורים לעבור ועם מקרים שאמורים
    להיכשל, וסופרים. מודל ייחוס פרוצדורלי קטן (עשרים שורות על רצף דגימות) נותן את
    מספר ההפרות הצפוי ואת המחזור של כל אחת, והטסטבנץ' מזריק הפרות אקראיות ודורש
    שוויון בין המונים של ה-checker למונים של המודל.

    #### השלבים { .sol-steps }

    <div class="steps" markdown>

    1. **עסקה תקינה :** `req` עולה במחזור 1, `ack` במחזור 3, `req` יורד במחזור 4. כל
       ארבע ה-properties מרוצות.
    2. **‏`ack` מאוחר :** `req` עולה במחזור 1, `ack` רק במחזור 5. חוק 2 נכשל במחזור 4,
       סוף החלון. חוקים 1, 3 ו-4 מרוצים (‏`req` מחזיק, ה-`ack` עם `req`, ו-`req` יורד
       אחריו).
    3. **‏`req` נופל :** `req` גבוה במחזורים 1 ו-2 ויורד במחזור 3 בלי `ack`. חוק 1 נכשל
       במחזור 3; חוק 2 נכשל במחזור 4 אם לא מגיע `ack` עד אז.
    4. **‏`ack` יתום :** `ack` במחזור 2 בלי `req`. חוק 3 נכשל במחזור 2.
    5. **הטסטבנץ' :** מחולל אקראי שבדרך כלל מתנהג יפה (‏`ack` אחרי 1 עד 3 מחזורים) ומדי
       פעם מזריק אחת משלוש ההפרות; מודל הייחוס רץ על אותן דגימות; בסוף משווים ארבעה
       מונים.

    </div>

    #### למה זה נכון { .sol-proof }

    **עסקה תקינה.** ‏`ack` במחזור השלישי אחרי העלייה, בתוך החלון :

    ```wavedrom
    { signal: [
      { name: "clk",   wave: "p......." },
      { name: "req",   wave: "01..0..." },
      { name: "ack",   wave: "0..10..." },
      { name: "cycle", wave: "========", data: ["0", "1", "2", "3", "4", "5", "6", "7"] }
    ], head: { text: "ok: rose at 1, ack at 3, req low at 4" } }
    ```

    **שלוש הפרות.** מלמעלה למטה : `ack` מאוחר (חוק 2 נכשל במחזור 4), `req` שנופל (חוק 1
    נכשל במחזור 3, חוק 2 במחזור 4), `ack` יתום (חוק 3 נכשל במחזור 2). שורה לכל חוק שנכשל,
    גבוהה במחזור שבו ה-assertion מדווחת :

    ```wavedrom
    { signal: [
      { name: "clk",      wave: "p......." },
      { name: "req",      wave: "01....0." },
      { name: "ack",      wave: "0....10." },
      { name: "rule 2",   wave: "0...10.." },
      {},
      { name: "req",      wave: "01.0...." },
      { name: "ack",      wave: "0......." },
      { name: "rule 1",   wave: "0..10..." },
      { name: "rule 2",   wave: "0...10.." },
      {},
      { name: "req",      wave: "0......." },
      { name: "ack",      wave: "0.10...." },
      { name: "rule 3",   wave: "0.10...." }
    ], head: { text: "late ack / req dropped / orphan ack" } }
    ```

    **אותם מחזורים במודל הייחוס.** על הרצפים האלה `check_handshake` מחזיר
    `{"late": [4]}`, ‏`{"hold": [3], "late": [4]}` ו-`{"orphan": [2]}` (ושאר הרשימות ריקות),
    וזה בדיוק מה שהבדיקות של הדף בודקות. הטסטבנץ' מריץ את ה-checker עם `--assert` על
    400 עסקאות אקראיות עם הפרות מוזרקות, ומשווה את ארבעת המונים למודל הייחוס שכתוב בו
    פרוצדורלית.

    **החוקים לא בלתי תלויים.** תקלה אחת יכולה להפיל שתי assertions : `req` שנשאר גבוה
    מחזור אחד אחרי ה-`ack` מפיל את חוק 4, ומחזור אחר כך את חוק 1, כשהוא נופל בלי `ack`.
    ב-`req 011110000000` עם `ack 000100000000` נכשלים חוק 4 במחזור 4 וחוק 1 במחזור 5. לכן
    המונים סופרים דיווחי כישלון ולא באגים, והטסטבנץ' משווה מונה מול מונה.

    **מוטציות.** את ה-assertions עצמן בודקים גם הפוך : מחליפים property בגרסה שגויה
    (מוטציה), ומחפשים רצף שבו הגרסה השגויה והנכונה לא מסכימות. רצף כזה מראה שהטסט היה
    תופס את הטעות. התיבה הבאה מוסיפה לדיאגרמות את הגרסאות השגויות של המלכודות, שורה של
    `rst_n` ו-`MAX_WAIT`. נסו :

    - **‏`|->` בחוק 4 :** ב"עסקה תקינה" המוטציה נכשלת במחזור 3, במחזור של ה-`ack`, וארבעת
      החוקים עוברים : התרעת שווא בכל עסקה תקינה.
    - **‏`req` במקום `$rose(req)` :** באותה עסקה המוטציה נכשלת במחזור 6, כי הניסיון שנפתח
      במחזור של ה-`ack` מחכה ל-`ack` נוסף.
    - **בלי `disable iff` :** ב"‏reset באמצע" ארבעת החוקים עוברים, והמוטציה נכשלת במחזורים 3
      ו-4 : ‏`req` נופל באיפוס, והחלון של העלייה במחזור 1 נסגר בלי `ack`.
    - **בלי `!ack` :** אחרי "ניקוי" לחצו על `req` ועל `ack` במחזור 1, על `req` במחזורים 3 ו-4
      ועל `ack` במחזור 4. חוק 2 נכשל במחזור 1, והמוטציה עוברת, כי ה-`ack` של העסקה השנייה
      נמצא בחלון של הראשונה.
    - **‏`MAX_WAIT` :** עם 1 העסקה התקינה נכשלת בחוק 2 במחזור 2, כי ה-`ack` שלה מגיע שני
      מחזורים אחרי העלייה.

    <div class="explorer" data-kind="handshake" data-mut="r4"></div>

    #### סיבוכיות { .sol-cost }

    מודל הייחוס : מעבר אחד על הרצף, \( O(n \cdot \text{max_wait}) \). הטסטבנץ' : ככל
    שמזריקים יותר סוגי הפרות, כך הביטחון שה-assertions באמת בודקות את מה שחשבנו גדל;
    assertion שלא נכשלה אף פעם בכל הרגרסיה היא ממצא, לא הצלחה.

## נקודות חשובות ושאלות המשך

??? trap "מלכודת : `|->` במקום `|=>` בחוק 4"
    ‏`ack |-> !req` דורש ש-`req` יהיה נמוך **באותה** דגימה שבה `ack` גבוה, בסתירה
    לחוק 3. ה-assertion הייתה נכשלת בכל עסקה תקינה. ההבדל בין החצים הוא מחזור שלם, ובדף
    החוזה כתוב "במחזור שאחרי". בתיבה של סעיף ב זו המוטציה הראשונה.

??? trap "מלכודת : חלון שנכשל בגלל reset"
    בלי `disable iff`, ‏`req` שעלה שני מחזורים לפני reset פותח חלון, האיפוס מוריד את
    `ack`, והחלון נסגר בלי `ack` : כישלון מדומה. כל property עם זמן צריכה `disable iff`
    על האיפוס (או `default disable iff` במודול). בתיבה של סעיף ב : "‏reset באמצע" עם
    המוטציה "בלי `disable iff`".

??? trap "מלכודת : assertion שתמיד עוברת"
    ‏assertion עם אנטצדנט שאף פעם לא מתקיים עוברת תמיד (vacuous pass) : למשל `$rose(req)`
    על אות שהטסט אף פעם לא מעלה, או שם של אות שגוי. ספירת הכישלונות לא תגלה את זה, כי אין
    כישלונות. בודקים גם כיסוי, `cover property` על האנטצדנט; בתיבה של סעיף א הטבלה סופרת
    כמה פעמים כל אנטצדנט התאים.

??? trap "מלכודת : `req` במקום `$rose(req)`"
    ‏`req |-> ##[1:3] ack` (בלי `$rose`) נראית כמו חוק 2, אבל היא פותחת ניסיון חדש בכל מחזור
    ש-`req` גבוה, וכל ניסיון סופר את החלון שלו מחדש. בעסקה תקינה `req` עדיין גבוה במחזור של
    ה-`ack`, ולכן גם שם נפתח ניסיון. הוא מחכה ל-`ack` חדש אחרי מחזור עד שלושה, ונכשל, כי
    `req` כבר ירד : assertion שנכשלת בכל עסקה תקינה. בתיבה של סעיף ב זו המוטציה השנייה.

??? followup "שאלות המשך"
    - **‏`ack` באותו מחזור :** אם הממשק מתיר `ack` צירופי באותו מחזור של `req`, איך
      משתנים חוקים 2 ו-4?

        ??? fu-answer "תשובה"
            חוק 2 מתחיל את החלון באותו מחזור, בלי ה-`!ack` שבתחילתו :
            ‏`$rose(req) |-> ##[0:3] ack`. חוק 4, ‏`ack |=> !req`, נשאר כמו שהוא : גם `req` של
            מחזור אחד עם `ack` באותו מחזור חייב לרדת מיד אחריו, וחוקים 1 ו-3 לא תלויים בזמן
            התגובה.

    - **עסקאות גב-אל-גב :** אם מותר ל-`req` להישאר גבוה אחרי `ack` ולהתחיל עסקה חדשה
      מיד, חוק 4 מתבטל ו-`$rose` כבר לא מזהה את העסקה השנייה. מה מחליף אותו?

        ??? fu-answer "תשובה"
            מגדירים התחלת עסקה : `req` גבוה, ובמחזור הקודם `req` היה נמוך או שהיה `ack`.
            במודול הבודק כותבים `let start = req && (!$past(req) || $past(ack));` (או sequence
            עם שם), וחוק 2 הופך ל-`start |-> !ack ##[1:3] ack`.

    - **‏valid / ready :** ב-AXI-stream `valid` חייב להחזיק עד `ready`, אבל `ready` רשאי
      להופיע לפני `valid` ואין חלון זמן. אילו מארבעת החוקים נשארים?

        ??? fu-answer "תשובה"
            רק חוק 1 נשאר, ‏`(valid && !ready) |=> valid` (ובדרך כלל גם `$stable(data)`). חוק 2
            נופל כי אין חלון זמן, חוק 3 כי `ready` מותר בלי `valid`, וחוק 4 כי `valid` רשאי
            להישאר גבוה להעברה הבאה.

    - **כיסוי :** כתבו `cover property` שמוודא שראינו `ack` אחרי 1, אחרי 2 ואחרי 3 מחזורים,
      כי assertion על חלון שתמיד נענה ב-1 לא בדקה את הגבול.

        ??? fu-answer "תשובה"
            שלוש properties, אחת לכל השהיה : ‏`$rose(req) ##1 ack`, ‏`$rose(req) ##1 !ack ##1 ack`
            ו-`$rose(req) ##1 !ack[*2] ##1 ack`, כל אחת ב-`cover property` עם אותו שעון
            ו-`disable iff`. כל אחת חייבת להיראות לפחות פעם אחת בריצה.
