---
id: 117
title: חילוק ארוך באותיות – איזו ספרה חסרה?
level: junior
difficulty: medium
kind: puzzle
tags: [logic-puzzles, digits, algorithms]
source: ""
added: 2027-01-01
---

## השאלה

לפניכם חילוק ארוך שבו כל ספרה הוחלפה באות. אותה אות היא תמיד אותה ספרה, ואותיות שונות הן
ספרות שונות. יש תשע אותיות ועשר ספרות, ולכן **ספרה אחת לא מופיעה בתרגיל**.

- **המשימה :** מצאו את הספרה של כל אות, ואת הספרה החסרה.
- **הדרך :** כל ספרה צריכה לנבוע מהתרגיל, בלי לנחש ובלי לנסות הצבות.
- **הכתיב :** המילים נקראות מימין לשמאל, אבל המספרים כתובים כרגיל, משמאל לימין. ספרה ראשונה
  של מספר היא לא 0.

??? interviewer "מה המראיין בודק"
    - **מאיפה מתחילים :** לזהות את העמודה שבה יש הכי פחות אפשרויות, במקום להתחיל מהקצה.
    - **תרגום למשוואות :** לכתוב כל עמודה כמשוואה, כולל ההלוואה מהעמודה הבאה.
    - **טיעון ולא ניחוש :** לפסול כל אפשרות אחרת בנימוק, כך שברור שהפתרון יחיד.

---

### סעיף א – צוק העיתים

המספר "העיתים" מחולק במספר "צוק". המנה היא המספר שמתחת לקו, והשארית היא השורה התחתונה.

<!-- gen 0 -->

<div class="cry-fig" dir="ltr" role="img" aria-label="החילוק הארוך של סעיף א, באותיות"><span class="cry-c" style="grid-area:1/2">ם</span><span class="cry-c" style="grid-area:1/3">י</span><span class="cry-c" style="grid-area:1/4">ת</span><span class="cry-c" style="grid-area:1/5">י</span><span class="cry-c" style="grid-area:1/6">ע</span><span class="cry-c" style="grid-area:1/7">ה</span><span class="cry-box" style="grid-area:1/9/auto/span 3"></span><span class="cry-c" style="grid-area:1/9">ק</span><span class="cry-c" style="grid-area:1/10">ו</span><span class="cry-c" style="grid-area:1/11">צ</span><span class="cry-c" style="grid-area:2/9">ה</span><span class="cry-c" style="grid-area:2/10">צ</span><span class="cry-c" style="grid-area:2/11">ו</span><span class="cry-c cry-sign" style="grid-area:2/1">−</span><span class="cry-c" style="grid-area:2/2">ע</span><span class="cry-c" style="grid-area:2/3">צ</span><span class="cry-c" style="grid-area:2/4">ג</span><span class="cry-c" style="grid-area:2/5">ו</span><span class="cry-line" style="grid-area:2/2/auto/span 4"></span><span class="cry-c" style="grid-area:3/3">ע</span><span class="cry-c" style="grid-area:3/4">ו</span><span class="cry-c" style="grid-area:3/5">ג</span><span class="cry-c" style="grid-area:3/6">ע</span><span class="cry-c cry-sign" style="grid-area:4/2">−</span><span class="cry-c" style="grid-area:4/3">ע</span><span class="cry-c" style="grid-area:4/4">ת</span><span class="cry-c" style="grid-area:4/5">ק</span><span class="cry-c" style="grid-area:4/6">צ</span><span class="cry-line" style="grid-area:4/3/auto/span 4"></span><span class="cry-c" style="grid-area:5/4">ת</span><span class="cry-c" style="grid-area:5/5">ו</span><span class="cry-c" style="grid-area:5/6">ה</span><span class="cry-c" style="grid-area:5/7">ה</span><span class="cry-c cry-sign" style="grid-area:6/3">−</span><span class="cry-c" style="grid-area:6/4">ת</span><span class="cry-c" style="grid-area:6/5">י</span><span class="cry-c" style="grid-area:6/6">ק</span><span class="cry-c" style="grid-area:6/7">ו</span><span class="cry-line" style="grid-area:6/4/auto/span 4"></span><span class="cry-c" style="grid-area:7/5">ו</span><span class="cry-c" style="grid-area:7/6">ו</span><span class="cry-c" style="grid-area:7/7">ק</span></div>

<!-- /gen -->

**מהי הספרה של כל אות, ואיזו ספרה חסרה?**

??? tip "רמז 1"
    שכחו לרגע מהכפל. יש כאן שלושה תרגילי חיסור, וכל עמודה בהם היא משוואה קטנה.

??? tip "רמז 2"
    חפשו עמודה שבה מחסירים אות ומקבלים בחזרה את האות שממנה החסרתם. מה אפשר להגיד על האות
    שהוחסרה?

??? tip "רמז 3"
    בחיסור השלישי המאות הן <bdo dir="ltr">ו − י = ו</bdo>, ולכן י היא 0. עכשיו עברו לעמודת האחדות של החיסור
    הראשון.

<div class="explorer" data-kind="letterdiv" data-part="a"></div>

??? success "פתרון סעיף א"
    !!! answer "תשובה בקצרה"
        הספרה החסרה היא **9**. התרגיל הוא 401037 חלקי 526, המנה היא 762 והשארית היא 225.

    #### הרעיון { .sol-idea }

    **כל עמודה היא משוואה.** החילוק הארוך הוא שלושה תרגילי חיסור. נקרא להם, מלמעלה למטה, חיסור 1,
    חיסור 2 וחיסור 3 :

    <!-- gen 1 -->

    <div class="cry-row"><div class="cry-case"><span class="cry-name"><span>חיסור 1</span></span><div class="cry-fig cry-small" dir="ltr" role="img" aria-label="תרגיל חיסור 1, עמודה אחרי עמודה"><span class="cry-c cry-place" style="grid-area:1/5">אחדות</span><span class="cry-c cry-place" style="grid-area:1/4">עשרות</span><span class="cry-c cry-place" style="grid-area:1/3">מאות</span><span class="cry-c cry-place" style="grid-area:1/2">אלפים</span><span class="cry-c" style="grid-area:3/5">י</span><span class="cry-c" style="grid-area:3/4">ת</span><span class="cry-c" style="grid-area:3/3">י</span><span class="cry-c" style="grid-area:3/2">ם</span><span class="cry-c" style="grid-area:4/5">ו</span><span class="cry-c" style="grid-area:4/4">ג</span><span class="cry-c" style="grid-area:4/3">צ</span><span class="cry-c" style="grid-area:4/2">ע</span><span class="cry-c" style="grid-area:5/5">ג</span><span class="cry-c" style="grid-area:5/4">ו</span><span class="cry-c" style="grid-area:5/3">ע</span><span class="cry-c cry-sign" style="grid-area:4/1">−</span><span class="cry-line" style="grid-area:4/2/auto/span 4"></span></div></div><div class="cry-case"><span class="cry-name"><span>חיסור 2</span></span><div class="cry-fig cry-small" dir="ltr" role="img" aria-label="תרגיל חיסור 2, עמודה אחרי עמודה"><span class="cry-c cry-place" style="grid-area:1/5">אחדות</span><span class="cry-c cry-place" style="grid-area:1/4">עשרות</span><span class="cry-c cry-place" style="grid-area:1/3">מאות</span><span class="cry-c cry-place" style="grid-area:1/2">אלפים</span><span class="cry-c" style="grid-area:3/5">ע</span><span class="cry-c" style="grid-area:3/4">ג</span><span class="cry-c" style="grid-area:3/3">ו</span><span class="cry-c" style="grid-area:3/2">ע</span><span class="cry-c" style="grid-area:4/5">צ</span><span class="cry-c" style="grid-area:4/4">ק</span><span class="cry-c" style="grid-area:4/3">ת</span><span class="cry-c" style="grid-area:4/2">ע</span><span class="cry-c" style="grid-area:5/5">ה</span><span class="cry-c" style="grid-area:5/4">ו</span><span class="cry-c" style="grid-area:5/3">ת</span><span class="cry-c cry-sign" style="grid-area:4/1">−</span><span class="cry-line" style="grid-area:4/2/auto/span 4"></span></div></div><div class="cry-case"><span class="cry-name"><span>חיסור 3</span></span><div class="cry-fig cry-small" dir="ltr" role="img" aria-label="תרגיל חיסור 3, עמודה אחרי עמודה"><span class="cry-c cry-place" style="grid-area:1/5">אחדות</span><span class="cry-c cry-place" style="grid-area:1/4">עשרות</span><span class="cry-c cry-place" style="grid-area:1/3">מאות</span><span class="cry-c cry-place" style="grid-area:1/2">אלפים</span><span class="cry-c" style="grid-area:3/5">ה</span><span class="cry-c" style="grid-area:3/4">ה</span><span class="cry-c" style="grid-area:3/3">ו</span><span class="cry-c" style="grid-area:3/2">ת</span><span class="cry-c" style="grid-area:4/5">ו</span><span class="cry-c" style="grid-area:4/4">ק</span><span class="cry-c" style="grid-area:4/3">י</span><span class="cry-c" style="grid-area:4/2">ת</span><span class="cry-c" style="grid-area:5/5">ק</span><span class="cry-c" style="grid-area:5/4">ו</span><span class="cry-c" style="grid-area:5/3">ו</span><span class="cry-c cry-sign" style="grid-area:4/1">−</span><span class="cry-line" style="grid-area:4/2/auto/span 4"></span></div></div></div>

    <!-- /gen -->

    בכל עמודה, הספרה העליונה פחות התחתונה נותנת את התוצאה, עם שני תיקונים אפשריים :

    - **העמודה לוותה 10 :** היא קיבלה 10 מהעמודה שמשמאלה. בציור כתוב מעליה <span dir="ltr">+10</span>.
    - **העמודה הלוותה 1 :** היא נתנה 1 לעמודה שמימינה. בציור כתוב מעליה <span dir="ltr">−1</span>.

    **שוללים במקום לנחש.** לכל אות, או לזוג אותיות, כותבים את כל האפשרויות שהעמודה משאירה. אפשרות
    נפסלת רק מאחת משלוש סיבות :

    - **לא ספרה :** יצא מספר גדול מ-9.
    - **תפוסה :** הספרה כבר שייכת לאות אחרת.
    - **לא מסתדרת :** בעמודה אחרת החיסור לא יוצא.

    **מתחילים איפה שאין ברירה.** עמודה שבה אות מופיעה פעמיים נותנת כמעט תמיד ספרה מיד. בציורים
    העמודה שמסתכלים עליה מודגשת, ספרה כחולה כבר הוכחה, וספרה סגולה היא אפשרות שבודקים.

    #### השלבים { .sol-steps }

    <div class="steps" markdown>

    1. **האות י היא 0.** מסתכלים על המאות של חיסור 3 : מתחילים מ-ו, מחסירים י, ומקבלים שוב ו.

        <!-- gen 2 -->

        <div class="cry-row"><div class="cry-case"><span class="cry-name"><span>חיסור 3</span></span><div class="cry-fig cry-small" dir="ltr" role="img" aria-label="תרגיל חיסור 3, עמודה אחרי עמודה"><span class="cry-c cry-place" style="grid-area:1/5">אחדות</span><span class="cry-c cry-place" style="grid-area:1/4">עשרות</span><span class="cry-c cry-place" style="grid-area:1/3">מאות</span><span class="cry-c cry-place" style="grid-area:1/2">אלפים</span><span class="cry-c" style="grid-area:3/5">ה</span><span class="cry-c" style="grid-area:3/4">ה</span><span class="cry-c is-on" style="grid-area:3/3">ו</span><span class="cry-c is-on" style="grid-area:3/2">ת</span><span class="cry-c" style="grid-area:4/5">ו</span><span class="cry-c" style="grid-area:4/4">ק</span><span class="cry-c is-on" style="grid-area:4/3">י</span><span class="cry-c is-on" style="grid-area:4/2">ת</span><span class="cry-c" style="grid-area:5/5">ק</span><span class="cry-c" style="grid-area:5/4">ו</span><span class="cry-c is-on" style="grid-area:5/3">ו</span><span class="cry-c is-on" style="grid-area:5/2"></span><span class="cry-c cry-sign" style="grid-area:4/1">−</span><span class="cry-line" style="grid-area:4/2/auto/span 4"></span></div></div></div>

        <!-- /gen -->

        - **האפשרויות :** אם חזרנו לאותה ספרה, ירדו בסך הכול 0 או 10.
        - **ירדו 10, נפסל :** ה-10 היה צריך לבוא מהאלפים, אבל שם <bdo dir="ltr">ת − ת = 0</bdo>, ואין ממה להלוות.
        - **ירד 0, נשאר :** לכן **<bdo dir="ltr">י = 0</bdo>**, והמאות גם לא הלוו 1 לעשרות.

    2. **הקשר בין ו ל-ג.** מסתכלים על האחדות של חיסור 1 : מ-0 מחסירים ו ומקבלים ג.

        <!-- gen 3 -->

        <div class="cry-row"><div class="cry-case"><span class="cry-name"><span>חיסור 1</span></span><div class="cry-fig cry-small" dir="ltr" role="img" aria-label="תרגיל חיסור 1, עמודה אחרי עמודה"><span class="cry-c cry-place" style="grid-area:1/5">אחדות</span><span class="cry-c cry-place" style="grid-area:1/4">עשרות</span><span class="cry-c cry-place" style="grid-area:1/3">מאות</span><span class="cry-c cry-place" style="grid-area:1/2">אלפים</span><span class="cry-c cry-lent" style="grid-area:2/5">+10</span><span class="cry-c cry-lent" style="grid-area:2/4">−1</span><span class="cry-c is-known is-on" style="grid-area:3/5">0</span><span class="cry-c" style="grid-area:3/4">ת</span><span class="cry-c is-known" style="grid-area:3/3">0</span><span class="cry-c" style="grid-area:3/2">ם</span><span class="cry-c is-on" style="grid-area:4/5">ו</span><span class="cry-c" style="grid-area:4/4">ג</span><span class="cry-c" style="grid-area:4/3">צ</span><span class="cry-c" style="grid-area:4/2">ע</span><span class="cry-c is-on" style="grid-area:5/5">ג</span><span class="cry-c" style="grid-area:5/4">ו</span><span class="cry-c" style="grid-area:5/3">ע</span><span class="cry-c cry-sign" style="grid-area:4/1">−</span><span class="cry-line" style="grid-area:4/2/auto/span 4"></span></div></div></div>

        <!-- /gen -->

        - **המשוואה :** האות ו היא לא 0, ולכן חייבים ללוות : <bdo dir="ltr">10 − ו = ג</bdo>, כלומר **<bdo dir="ltr">ו + ג = 10</bdo>**.
        - **האפשרויות :** כל זוג ספרות שסכומו 10. הזוג 5 ו-5 נפסל, כי אלה שתי אותיות שונות.

        <!-- gen 4 -->

        <div class="cry-opts"><span class="cry-o"><bdo dir="ltr">ו = 1</bdo><bdo dir="ltr">ג = 9</bdo></span><span class="cry-o"><bdo dir="ltr">ו = 2</bdo><bdo dir="ltr">ג = 8</bdo></span><span class="cry-o"><bdo dir="ltr">ו = 3</bdo><bdo dir="ltr">ג = 7</bdo></span><span class="cry-o"><bdo dir="ltr">ו = 4</bdo><bdo dir="ltr">ג = 6</bdo></span><span class="cry-o is-out"><bdo dir="ltr">ו = 5</bdo><bdo dir="ltr">ג = 5</bdo><i>אותה ספרה</i></span><span class="cry-o"><bdo dir="ltr">ו = 6</bdo><bdo dir="ltr">ג = 4</bdo></span><span class="cry-o"><bdo dir="ltr">ו = 7</bdo><bdo dir="ltr">ג = 3</bdo></span><span class="cry-o"><bdo dir="ltr">ו = 8</bdo><bdo dir="ltr">ג = 2</bdo></span><span class="cry-o"><bdo dir="ltr">ו = 9</bdo><bdo dir="ltr">ג = 1</bdo></span></div>

        <!-- /gen -->

    3. **האות ת היא 1.** מסתכלים על העשרות של חיסור 1 : מ-ת יורד 1 שהולווה לאחדות, יורדת ג, ומקבלים ו.

        <!-- gen 5 -->

        <div class="cry-row"><div class="cry-case is-bad"><span class="cry-name"><span>חיסור 1, העשרות לא לוו</span><b>✗ נפסל</b></span><div class="cry-fig cry-small" dir="ltr" role="img" aria-label="תרגיל חיסור 1, עמודה אחרי עמודה"><span class="cry-c cry-place" style="grid-area:1/5">אחדות</span><span class="cry-c cry-place" style="grid-area:1/4">עשרות</span><span class="cry-c cry-place" style="grid-area:1/3">מאות</span><span class="cry-c cry-place" style="grid-area:1/2">אלפים</span><span class="cry-c cry-lent" style="grid-area:2/5">+10</span><span class="cry-c cry-lent" style="grid-area:2/4">−1</span><span class="cry-c is-known" style="grid-area:3/5">0</span><span class="cry-c is-try is-on" style="grid-area:3/4">11</span><span class="cry-c is-known" style="grid-area:3/3">0</span><span class="cry-c" style="grid-area:3/2">ם</span><span class="cry-c" style="grid-area:4/5">ו</span><span class="cry-c is-on" style="grid-area:4/4">ג</span><span class="cry-c" style="grid-area:4/3">צ</span><span class="cry-c" style="grid-area:4/2">ע</span><span class="cry-c" style="grid-area:5/5">ג</span><span class="cry-c is-on" style="grid-area:5/4">ו</span><span class="cry-c" style="grid-area:5/3">ע</span><span class="cry-c cry-sign" style="grid-area:4/1">−</span><span class="cry-line" style="grid-area:4/2/auto/span 4"></span></div></div><div class="cry-case is-ok"><span class="cry-name"><span>חיסור 1, העשרות לוו 10</span><b>✓ מתאים</b></span><div class="cry-fig cry-small" dir="ltr" role="img" aria-label="תרגיל חיסור 1, עמודה אחרי עמודה"><span class="cry-c cry-place" style="grid-area:1/5">אחדות</span><span class="cry-c cry-place" style="grid-area:1/4">עשרות</span><span class="cry-c cry-place" style="grid-area:1/3">מאות</span><span class="cry-c cry-place" style="grid-area:1/2">אלפים</span><span class="cry-c cry-lent" style="grid-area:2/5">+10</span><span class="cry-c cry-lent" style="grid-area:2/4">+10<br>−1</span><span class="cry-c cry-lent" style="grid-area:2/3">−1</span><span class="cry-c is-known" style="grid-area:3/5">0</span><span class="cry-c is-try is-on" style="grid-area:3/4">1</span><span class="cry-c is-known" style="grid-area:3/3">0</span><span class="cry-c" style="grid-area:3/2">ם</span><span class="cry-c" style="grid-area:4/5">ו</span><span class="cry-c is-on" style="grid-area:4/4">ג</span><span class="cry-c" style="grid-area:4/3">צ</span><span class="cry-c" style="grid-area:4/2">ע</span><span class="cry-c" style="grid-area:5/5">ג</span><span class="cry-c is-on" style="grid-area:5/4">ו</span><span class="cry-c" style="grid-area:5/3">ע</span><span class="cry-c cry-sign" style="grid-area:4/1">−</span><span class="cry-line" style="grid-area:4/2/auto/span 4"></span></div></div></div>

        <!-- /gen -->

        - **העשרות לא לוו, נפסל :** <bdo dir="ltr">ת − 1 − ג = ו</bdo>, כלומר <bdo dir="ltr">ת = ו + ג + 1 = 11</bdo>. זו לא ספרה.
        - **העשרות לוו 10, נשאר :** <bdo dir="ltr">ת = 11 − 10</bdo>, ולכן **<bdo dir="ltr">ת = 1</bdo>**.
        - **מה זה שולל :** הספרה 1 תפוסה, ולכן שני זוגות של ו ו-ג יורדים מהרשימה.

        <!-- gen 6 -->

        <div class="cry-opts"><span class="cry-o is-out"><bdo dir="ltr">ו = 1</bdo><bdo dir="ltr">ג = 9</bdo><i>1 תפוסה</i></span><span class="cry-o"><bdo dir="ltr">ו = 2</bdo><bdo dir="ltr">ג = 8</bdo></span><span class="cry-o"><bdo dir="ltr">ו = 3</bdo><bdo dir="ltr">ג = 7</bdo></span><span class="cry-o"><bdo dir="ltr">ו = 4</bdo><bdo dir="ltr">ג = 6</bdo></span><span class="cry-o"><bdo dir="ltr">ו = 6</bdo><bdo dir="ltr">ג = 4</bdo></span><span class="cry-o"><bdo dir="ltr">ו = 7</bdo><bdo dir="ltr">ג = 3</bdo></span><span class="cry-o"><bdo dir="ltr">ו = 8</bdo><bdo dir="ltr">ג = 2</bdo></span><span class="cry-o is-out"><bdo dir="ltr">ו = 9</bdo><bdo dir="ltr">ג = 1</bdo><i>1 תפוסה</i></span></div>

        <!-- /gen -->

    4. **האותיות ו ו-ג הן 2 ו-8.** מסתכלים על המאות של חיסור 2 : מ-ו מחסירים 1 ומקבלים 1. העמודה לא
       לוותה, כי באלפים <bdo dir="ltr">ע − ע = 0</bdo>.

        <!-- gen 7 -->

        <div class="cry-row"><div class="cry-case"><span class="cry-name"><span>חיסור 2</span></span><div class="cry-fig cry-small" dir="ltr" role="img" aria-label="תרגיל חיסור 2, עמודה אחרי עמודה"><span class="cry-c cry-place" style="grid-area:1/5">אחדות</span><span class="cry-c cry-place" style="grid-area:1/4">עשרות</span><span class="cry-c cry-place" style="grid-area:1/3">מאות</span><span class="cry-c cry-place" style="grid-area:1/2">אלפים</span><span class="cry-c" style="grid-area:3/5">ע</span><span class="cry-c" style="grid-area:3/4">ג</span><span class="cry-c is-on" style="grid-area:3/3">ו</span><span class="cry-c is-on" style="grid-area:3/2">ע</span><span class="cry-c" style="grid-area:4/5">צ</span><span class="cry-c" style="grid-area:4/4">ק</span><span class="cry-c is-known is-on" style="grid-area:4/3">1</span><span class="cry-c is-on" style="grid-area:4/2">ע</span><span class="cry-c" style="grid-area:5/5">ה</span><span class="cry-c" style="grid-area:5/4">ו</span><span class="cry-c is-known is-on" style="grid-area:5/3">1</span><span class="cry-c is-on" style="grid-area:5/2"></span><span class="cry-c cry-sign" style="grid-area:4/1">−</span><span class="cry-line" style="grid-area:4/2/auto/span 4"></span></div></div></div>

        <!-- /gen -->

        - **המאות לא הלוו לעשרות :** <bdo dir="ltr">ו − 1 = 1</bdo>, ולכן <bdo dir="ltr">ו = 2</bdo> ו-<bdo dir="ltr">ג = 8</bdo>.
        - **המאות הלוו 1 לעשרות :** <bdo dir="ltr">ו − 1 − 1 = 1</bdo>, ולכן <bdo dir="ltr">ו = 3</bdo> ו-<bdo dir="ltr">ג = 7</bdo>.
        - **שאר הזוגות, נפסלו :** ו היא רק 2 או 3.

        את שני הזוגות שנשארו בודקים בעשרות של אותו חיסור, שבהן <bdo dir="ltr">ג − ק</bdo> נותן ו :

        <!-- gen 8 -->

        <div class="cry-row"><div class="cry-case is-bad"><span class="cry-name"><span>חיסור 2, אם <bdo dir="ltr">ו = 3</bdo> ו-<bdo dir="ltr">ג = 7</bdo></span><b>✗ נפסל</b></span><div class="cry-fig cry-small" dir="ltr" role="img" aria-label="תרגיל חיסור 2, עמודה אחרי עמודה"><span class="cry-c cry-place" style="grid-area:1/5">אחדות</span><span class="cry-c cry-place" style="grid-area:1/4">עשרות</span><span class="cry-c cry-place" style="grid-area:1/3">מאות</span><span class="cry-c cry-place" style="grid-area:1/2">אלפים</span><span class="cry-c cry-lent" style="grid-area:2/4">+10</span><span class="cry-c cry-lent" style="grid-area:2/3">−1</span><span class="cry-c" style="grid-area:3/5">ע</span><span class="cry-c is-try is-on" style="grid-area:3/4">7</span><span class="cry-c is-try" style="grid-area:3/3">3</span><span class="cry-c" style="grid-area:3/2">ע</span><span class="cry-c" style="grid-area:4/5">צ</span><span class="cry-c is-on" style="grid-area:4/4">ק</span><span class="cry-c is-known" style="grid-area:4/3">1</span><span class="cry-c" style="grid-area:4/2">ע</span><span class="cry-c" style="grid-area:5/5">ה</span><span class="cry-c is-try is-on" style="grid-area:5/4">3</span><span class="cry-c is-known" style="grid-area:5/3">1</span><span class="cry-c cry-sign" style="grid-area:4/1">−</span><span class="cry-line" style="grid-area:4/2/auto/span 4"></span></div></div><div class="cry-case is-ok"><span class="cry-name"><span>חיסור 2, אם <bdo dir="ltr">ו = 2</bdo> ו-<bdo dir="ltr">ג = 8</bdo></span><b>✓ מתאים</b></span><div class="cry-fig cry-small" dir="ltr" role="img" aria-label="תרגיל חיסור 2, עמודה אחרי עמודה"><span class="cry-c cry-place" style="grid-area:1/5">אחדות</span><span class="cry-c cry-place" style="grid-area:1/4">עשרות</span><span class="cry-c cry-place" style="grid-area:1/3">מאות</span><span class="cry-c cry-place" style="grid-area:1/2">אלפים</span><span class="cry-c" style="grid-area:3/5">ע</span><span class="cry-c is-try is-on" style="grid-area:3/4">8</span><span class="cry-c is-try" style="grid-area:3/3">2</span><span class="cry-c" style="grid-area:3/2">ע</span><span class="cry-c" style="grid-area:4/5">צ</span><span class="cry-c is-on" style="grid-area:4/4">ק</span><span class="cry-c is-known" style="grid-area:4/3">1</span><span class="cry-c" style="grid-area:4/2">ע</span><span class="cry-c" style="grid-area:5/5">ה</span><span class="cry-c is-try is-on" style="grid-area:5/4">2</span><span class="cry-c is-known" style="grid-area:5/3">1</span><span class="cry-c cry-sign" style="grid-area:4/1">−</span><span class="cry-line" style="grid-area:4/2/auto/span 4"></span></div></div></div>

        <!-- /gen -->

        - **הזוג 3 ו-7, נפסל :** כאן העשרות לוו 10, ולכן <bdo dir="ltr">17 − ק = 3</bdo> ו-ק היא 14. אם העשרות גם הלוו
          1 לאחדות, ק היא 13. שתיהן לא ספרות.
        - **הזוג 2 ו-8, נשאר :** מ-8 מגיעים ל-2, וזה אפשרי. לכן **<bdo dir="ltr">ו = 2</bdo>** ו-**<bdo dir="ltr">ג = 8</bdo>**.

    5. **האותיות ק ו-ה הן 5 ו-7.** ממשיכים עם העשרות של חיסור 2. מ-8 ל-2 ירדו בדיוק 6, ויש שתי דרכים
       לרדת 6 :

        <!-- gen 9 -->

        <div class="cry-row"><div class="cry-case"><span class="cry-name"><span>חיסור 2, העשרות לא הלוו</span></span><div class="cry-fig cry-small" dir="ltr" role="img" aria-label="תרגיל חיסור 2, עמודה אחרי עמודה"><span class="cry-c cry-place" style="grid-area:1/5">אחדות</span><span class="cry-c cry-place" style="grid-area:1/4">עשרות</span><span class="cry-c cry-place" style="grid-area:1/3">מאות</span><span class="cry-c cry-place" style="grid-area:1/2">אלפים</span><span class="cry-c" style="grid-area:3/5">ע</span><span class="cry-c is-known is-on" style="grid-area:3/4">8</span><span class="cry-c is-known" style="grid-area:3/3">2</span><span class="cry-c" style="grid-area:3/2">ע</span><span class="cry-c" style="grid-area:4/5">צ</span><span class="cry-c is-try is-on" style="grid-area:4/4">6</span><span class="cry-c is-known" style="grid-area:4/3">1</span><span class="cry-c" style="grid-area:4/2">ע</span><span class="cry-c" style="grid-area:5/5">ה</span><span class="cry-c is-known is-on" style="grid-area:5/4">2</span><span class="cry-c is-known" style="grid-area:5/3">1</span><span class="cry-c cry-sign" style="grid-area:4/1">−</span><span class="cry-line" style="grid-area:4/2/auto/span 4"></span></div></div><div class="cry-case"><span class="cry-name"><span>חיסור 2, העשרות הלוו 1</span></span><div class="cry-fig cry-small" dir="ltr" role="img" aria-label="תרגיל חיסור 2, עמודה אחרי עמודה"><span class="cry-c cry-place" style="grid-area:1/5">אחדות</span><span class="cry-c cry-place" style="grid-area:1/4">עשרות</span><span class="cry-c cry-place" style="grid-area:1/3">מאות</span><span class="cry-c cry-place" style="grid-area:1/2">אלפים</span><span class="cry-c cry-lent" style="grid-area:2/5">+10</span><span class="cry-c cry-lent" style="grid-area:2/4">−1</span><span class="cry-c" style="grid-area:3/5">ע</span><span class="cry-c is-known is-on" style="grid-area:3/4">8</span><span class="cry-c is-known" style="grid-area:3/3">2</span><span class="cry-c" style="grid-area:3/2">ע</span><span class="cry-c" style="grid-area:4/5">צ</span><span class="cry-c is-try is-on" style="grid-area:4/4">5</span><span class="cry-c is-known" style="grid-area:4/3">1</span><span class="cry-c" style="grid-area:4/2">ע</span><span class="cry-c" style="grid-area:5/5">ה</span><span class="cry-c is-known is-on" style="grid-area:5/4">2</span><span class="cry-c is-known" style="grid-area:5/3">1</span><span class="cry-c cry-sign" style="grid-area:4/1">−</span><span class="cry-line" style="grid-area:4/2/auto/span 4"></span></div></div></div>

        <!-- /gen -->

        - **העשרות לא הלוו :** כל ה-6 הם ק, כלומר <bdo dir="ltr">8 − ק = 2</bdo> ו-<bdo dir="ltr">ק = 6</bdo>.
        - **העשרות הלוו 1 לאחדות :** <bdo dir="ltr">8 − 1 − ק = 2</bdo>, ולכן <bdo dir="ltr">ק = 5</bdo>.

        כדי לבחור, עוברים לאחדות של חיסור 3 : מ-ה מחסירים 2 ומקבלים ק. אילו העמודה לוותה 10, ק הייתה
        <bdo dir="ltr">ה + 8</bdo>, כלומר לפחות 8. לכן <bdo dir="ltr">ה = ק + 2</bdo> :

        <!-- gen 10 -->

        <div class="cry-row"><div class="cry-case is-bad"><span class="cry-name"><span>חיסור 3, אם <bdo dir="ltr">ק = 6</bdo> ו-<bdo dir="ltr">ה = 8</bdo></span><b>✗ נפסל</b></span><div class="cry-fig cry-small" dir="ltr" role="img" aria-label="תרגיל חיסור 3, עמודה אחרי עמודה"><span class="cry-c cry-place" style="grid-area:1/5">אחדות</span><span class="cry-c cry-place" style="grid-area:1/4">עשרות</span><span class="cry-c cry-place" style="grid-area:1/3">מאות</span><span class="cry-c cry-place" style="grid-area:1/2">אלפים</span><span class="cry-c is-try is-on" style="grid-area:3/5">8</span><span class="cry-c is-try" style="grid-area:3/4">8</span><span class="cry-c is-known" style="grid-area:3/3">2</span><span class="cry-c is-known" style="grid-area:3/2">1</span><span class="cry-c is-known is-on" style="grid-area:4/5">2</span><span class="cry-c is-try" style="grid-area:4/4">6</span><span class="cry-c is-known" style="grid-area:4/3">0</span><span class="cry-c is-known" style="grid-area:4/2">1</span><span class="cry-c is-try is-on" style="grid-area:5/5">6</span><span class="cry-c is-known" style="grid-area:5/4">2</span><span class="cry-c is-known" style="grid-area:5/3">2</span><span class="cry-c cry-sign" style="grid-area:4/1">−</span><span class="cry-line" style="grid-area:4/2/auto/span 4"></span></div></div><div class="cry-case is-ok"><span class="cry-name"><span>חיסור 3, אם <bdo dir="ltr">ק = 5</bdo> ו-<bdo dir="ltr">ה = 7</bdo></span><b>✓ מתאים</b></span><div class="cry-fig cry-small" dir="ltr" role="img" aria-label="תרגיל חיסור 3, עמודה אחרי עמודה"><span class="cry-c cry-place" style="grid-area:1/5">אחדות</span><span class="cry-c cry-place" style="grid-area:1/4">עשרות</span><span class="cry-c cry-place" style="grid-area:1/3">מאות</span><span class="cry-c cry-place" style="grid-area:1/2">אלפים</span><span class="cry-c is-try is-on" style="grid-area:3/5">7</span><span class="cry-c is-try" style="grid-area:3/4">7</span><span class="cry-c is-known" style="grid-area:3/3">2</span><span class="cry-c is-known" style="grid-area:3/2">1</span><span class="cry-c is-known is-on" style="grid-area:4/5">2</span><span class="cry-c is-try" style="grid-area:4/4">5</span><span class="cry-c is-known" style="grid-area:4/3">0</span><span class="cry-c is-known" style="grid-area:4/2">1</span><span class="cry-c is-try is-on" style="grid-area:5/5">5</span><span class="cry-c is-known" style="grid-area:5/4">2</span><span class="cry-c is-known" style="grid-area:5/3">2</span><span class="cry-c cry-sign" style="grid-area:4/1">−</span><span class="cry-line" style="grid-area:4/2/auto/span 4"></span></div></div></div>

        <!-- /gen -->

        - **אם ק היא 6, נפסל :** ה היא 8, אבל 8 כבר תפוסה על ידי ג.
        - **אם ק היא 5, נשאר :** ה היא 7, והיא פנויה. לכן **<bdo dir="ltr">ק = 5</bdo>** ו-**<bdo dir="ltr">ה = 7</bdo>**.

    6. **האותיות ע ו-צ הן 3 ו-6.** הספרות הפנויות הן 3, 4, 6 ו-9. מסתכלים קודם על האחדות של חיסור 2 :
       ק היא 5, ולכן העשרות הלוו 1 והאחדות לוו 10.

        <!-- gen 11 -->

        <div class="cry-row"><div class="cry-case"><span class="cry-name"><span>חיסור 2</span></span><div class="cry-fig cry-small" dir="ltr" role="img" aria-label="תרגיל חיסור 2, עמודה אחרי עמודה"><span class="cry-c cry-place" style="grid-area:1/5">אחדות</span><span class="cry-c cry-place" style="grid-area:1/4">עשרות</span><span class="cry-c cry-place" style="grid-area:1/3">מאות</span><span class="cry-c cry-place" style="grid-area:1/2">אלפים</span><span class="cry-c cry-lent" style="grid-area:2/5">+10</span><span class="cry-c cry-lent" style="grid-area:2/4">−1</span><span class="cry-c is-on" style="grid-area:3/5">ע</span><span class="cry-c is-known" style="grid-area:3/4">8</span><span class="cry-c is-known" style="grid-area:3/3">2</span><span class="cry-c" style="grid-area:3/2">ע</span><span class="cry-c is-on" style="grid-area:4/5">צ</span><span class="cry-c is-known" style="grid-area:4/4">5</span><span class="cry-c is-known" style="grid-area:4/3">1</span><span class="cry-c" style="grid-area:4/2">ע</span><span class="cry-c is-known is-on" style="grid-area:5/5">7</span><span class="cry-c is-known" style="grid-area:5/4">2</span><span class="cry-c is-known" style="grid-area:5/3">1</span><span class="cry-c cry-sign" style="grid-area:4/1">−</span><span class="cry-line" style="grid-area:4/2/auto/span 4"></span></div></div></div>

        <!-- /gen -->

        - **המשוואה הראשונה :** <bdo dir="ltr">10 + ע − צ = 7</bdo>, כלומר **<bdo dir="ltr">צ = ע + 3</bdo>**. מציבים ב-ע כל ספרה פנויה :

        <!-- gen 12 -->

        <div class="cry-opts"><span class="cry-o"><bdo dir="ltr">ע = 3</bdo><bdo dir="ltr">צ = 6</bdo></span><span class="cry-o is-out"><bdo dir="ltr">ע = 4</bdo><bdo dir="ltr">צ = 7</bdo><i>7 תפוסה</i></span><span class="cry-o"><bdo dir="ltr">ע = 6</bdo><bdo dir="ltr">צ = 9</bdo></span><span class="cry-o is-out"><bdo dir="ltr">ע = 9</bdo><bdo dir="ltr">צ = 12</bdo><i>לא ספרה</i></span></div>

        <!-- /gen -->

        - **המשוואה השנייה :** במאות של חיסור 1 מתחילים מ-0, לווים 10, ומלווים 1 לעשרות :
          <bdo dir="ltr">10 − 1 − צ = ע</bdo>, כלומר **<bdo dir="ltr">ע + צ = 9</bdo>**. בודקים בה את שני הזוגות שנשארו :

        <!-- gen 13 -->

        <div class="cry-row"><div class="cry-case is-bad"><span class="cry-name"><span>חיסור 1, אם <bdo dir="ltr">ע = 6</bdo> ו-<bdo dir="ltr">צ = 9</bdo></span><b>✗ נפסל</b></span><div class="cry-fig cry-small" dir="ltr" role="img" aria-label="תרגיל חיסור 1, עמודה אחרי עמודה"><span class="cry-c cry-place" style="grid-area:1/5">אחדות</span><span class="cry-c cry-place" style="grid-area:1/4">עשרות</span><span class="cry-c cry-place" style="grid-area:1/3">מאות</span><span class="cry-c cry-place" style="grid-area:1/2">אלפים</span><span class="cry-c cry-lent" style="grid-area:2/5">+10</span><span class="cry-c cry-lent" style="grid-area:2/4">+10<br>−1</span><span class="cry-c cry-lent" style="grid-area:2/3">+10<br>−1</span><span class="cry-c cry-lent" style="grid-area:2/2">−1</span><span class="cry-c is-known" style="grid-area:3/5">0</span><span class="cry-c is-known" style="grid-area:3/4">1</span><span class="cry-c is-known is-on" style="grid-area:3/3">0</span><span class="cry-c" style="grid-area:3/2">ם</span><span class="cry-c is-known" style="grid-area:4/5">2</span><span class="cry-c is-known" style="grid-area:4/4">8</span><span class="cry-c is-try is-on" style="grid-area:4/3">9</span><span class="cry-c is-try" style="grid-area:4/2">6</span><span class="cry-c is-known" style="grid-area:5/5">8</span><span class="cry-c is-known" style="grid-area:5/4">2</span><span class="cry-c is-try is-on" style="grid-area:5/3">6</span><span class="cry-c cry-sign" style="grid-area:4/1">−</span><span class="cry-line" style="grid-area:4/2/auto/span 4"></span></div></div><div class="cry-case is-ok"><span class="cry-name"><span>חיסור 1, אם <bdo dir="ltr">ע = 3</bdo> ו-<bdo dir="ltr">צ = 6</bdo></span><b>✓ מתאים</b></span><div class="cry-fig cry-small" dir="ltr" role="img" aria-label="תרגיל חיסור 1, עמודה אחרי עמודה"><span class="cry-c cry-place" style="grid-area:1/5">אחדות</span><span class="cry-c cry-place" style="grid-area:1/4">עשרות</span><span class="cry-c cry-place" style="grid-area:1/3">מאות</span><span class="cry-c cry-place" style="grid-area:1/2">אלפים</span><span class="cry-c cry-lent" style="grid-area:2/5">+10</span><span class="cry-c cry-lent" style="grid-area:2/4">+10<br>−1</span><span class="cry-c cry-lent" style="grid-area:2/3">+10<br>−1</span><span class="cry-c cry-lent" style="grid-area:2/2">−1</span><span class="cry-c is-known" style="grid-area:3/5">0</span><span class="cry-c is-known" style="grid-area:3/4">1</span><span class="cry-c is-known is-on" style="grid-area:3/3">0</span><span class="cry-c" style="grid-area:3/2">ם</span><span class="cry-c is-known" style="grid-area:4/5">2</span><span class="cry-c is-known" style="grid-area:4/4">8</span><span class="cry-c is-try is-on" style="grid-area:4/3">6</span><span class="cry-c is-try" style="grid-area:4/2">3</span><span class="cry-c is-known" style="grid-area:5/5">8</span><span class="cry-c is-known" style="grid-area:5/4">2</span><span class="cry-c is-try is-on" style="grid-area:5/3">3</span><span class="cry-c cry-sign" style="grid-area:4/1">−</span><span class="cry-line" style="grid-area:4/2/auto/span 4"></span></div></div></div>

        <!-- /gen -->

        - **הזוג 6 ו-9, נפסל :** <bdo dir="ltr">9 − 9 = 0</bdo>, אבל בתוצאה צריך להיות 6.
        - **הזוג 3 ו-6, נשאר :** <bdo dir="ltr">9 − 6 = 3</bdo>, בדיוק כמו בתוצאה. לכן **<bdo dir="ltr">ע = 3</bdo>** ו-**<bdo dir="ltr">צ = 6</bdo>**.

    7. **האות ם היא 4.** הספרות הפנויות הן 4 ו-9. מסתכלים על האלפים של חיסור 1 : מ-ם יורד 1 שהולווה
       למאות, יורדת 3, ולא נשאר כלום.

        <!-- gen 14 -->

        <div class="cry-row"><div class="cry-case is-bad"><span class="cry-name"><span>חיסור 1, אם <bdo dir="ltr">ם = 9</bdo></span><b>✗ נפסל</b></span><div class="cry-fig cry-small" dir="ltr" role="img" aria-label="תרגיל חיסור 1, עמודה אחרי עמודה"><span class="cry-c cry-place" style="grid-area:1/5">אחדות</span><span class="cry-c cry-place" style="grid-area:1/4">עשרות</span><span class="cry-c cry-place" style="grid-area:1/3">מאות</span><span class="cry-c cry-place" style="grid-area:1/2">אלפים</span><span class="cry-c cry-lent" style="grid-area:2/5">+10</span><span class="cry-c cry-lent" style="grid-area:2/4">+10<br>−1</span><span class="cry-c cry-lent" style="grid-area:2/3">+10<br>−1</span><span class="cry-c cry-lent" style="grid-area:2/2">−1</span><span class="cry-c is-known" style="grid-area:3/5">0</span><span class="cry-c is-known" style="grid-area:3/4">1</span><span class="cry-c is-known" style="grid-area:3/3">0</span><span class="cry-c is-try is-on" style="grid-area:3/2">9</span><span class="cry-c is-known" style="grid-area:4/5">2</span><span class="cry-c is-known" style="grid-area:4/4">8</span><span class="cry-c is-known" style="grid-area:4/3">6</span><span class="cry-c is-known is-on" style="grid-area:4/2">3</span><span class="cry-c is-known" style="grid-area:5/5">8</span><span class="cry-c is-known" style="grid-area:5/4">2</span><span class="cry-c is-known" style="grid-area:5/3">3</span><span class="cry-c is-on" style="grid-area:5/2"></span><span class="cry-c cry-sign" style="grid-area:4/1">−</span><span class="cry-line" style="grid-area:4/2/auto/span 4"></span></div></div><div class="cry-case is-ok"><span class="cry-name"><span>חיסור 1, אם <bdo dir="ltr">ם = 4</bdo></span><b>✓ מתאים</b></span><div class="cry-fig cry-small" dir="ltr" role="img" aria-label="תרגיל חיסור 1, עמודה אחרי עמודה"><span class="cry-c cry-place" style="grid-area:1/5">אחדות</span><span class="cry-c cry-place" style="grid-area:1/4">עשרות</span><span class="cry-c cry-place" style="grid-area:1/3">מאות</span><span class="cry-c cry-place" style="grid-area:1/2">אלפים</span><span class="cry-c cry-lent" style="grid-area:2/5">+10</span><span class="cry-c cry-lent" style="grid-area:2/4">+10<br>−1</span><span class="cry-c cry-lent" style="grid-area:2/3">+10<br>−1</span><span class="cry-c cry-lent" style="grid-area:2/2">−1</span><span class="cry-c is-known" style="grid-area:3/5">0</span><span class="cry-c is-known" style="grid-area:3/4">1</span><span class="cry-c is-known" style="grid-area:3/3">0</span><span class="cry-c is-try is-on" style="grid-area:3/2">4</span><span class="cry-c is-known" style="grid-area:4/5">2</span><span class="cry-c is-known" style="grid-area:4/4">8</span><span class="cry-c is-known" style="grid-area:4/3">6</span><span class="cry-c is-known is-on" style="grid-area:4/2">3</span><span class="cry-c is-known" style="grid-area:5/5">8</span><span class="cry-c is-known" style="grid-area:5/4">2</span><span class="cry-c is-known" style="grid-area:5/3">3</span><span class="cry-c is-on" style="grid-area:5/2"></span><span class="cry-c cry-sign" style="grid-area:4/1">−</span><span class="cry-line" style="grid-area:4/2/auto/span 4"></span></div></div></div>

        <!-- /gen -->

        - **אם ם היא 9, נפסל :** <bdo dir="ltr">9 − 1 − 3 = 5</bdo>, אבל מקום האלפים בתוצאה ריק.
        - **אם ם היא 4, נשאר :** <bdo dir="ltr">4 − 1 − 3 = 0</bdo>. לכן **<bdo dir="ltr">ם = 4</bdo>**.

    8. **הספרה החסרה.** מצאנו את 0, 1, 2, 3, 4, 5, 6, 7 ו-8. נשארה **9**.

    </div>

    <!-- gen 15 -->

    <div class="cry-fig" dir="ltr" role="img" aria-label="החילוק הארוך של סעיף א, פתור, בספרות"><span class="cry-c is-known" style="grid-area:1/2">4</span><span class="cry-c is-known" style="grid-area:1/3">0</span><span class="cry-c is-known" style="grid-area:1/4">1</span><span class="cry-c is-known" style="grid-area:1/5">0</span><span class="cry-c is-known" style="grid-area:1/6">3</span><span class="cry-c is-known" style="grid-area:1/7">7</span><span class="cry-box" style="grid-area:1/9/auto/span 3"></span><span class="cry-c is-known" style="grid-area:1/9">5</span><span class="cry-c is-known" style="grid-area:1/10">2</span><span class="cry-c is-known" style="grid-area:1/11">6</span><span class="cry-c is-known" style="grid-area:2/9">7</span><span class="cry-c is-known" style="grid-area:2/10">6</span><span class="cry-c is-known" style="grid-area:2/11">2</span><span class="cry-c cry-sign" style="grid-area:2/1">−</span><span class="cry-c is-known" style="grid-area:2/2">3</span><span class="cry-c is-known" style="grid-area:2/3">6</span><span class="cry-c is-known" style="grid-area:2/4">8</span><span class="cry-c is-known" style="grid-area:2/5">2</span><span class="cry-line" style="grid-area:2/2/auto/span 4"></span><span class="cry-c is-known" style="grid-area:3/3">3</span><span class="cry-c is-known" style="grid-area:3/4">2</span><span class="cry-c is-known" style="grid-area:3/5">8</span><span class="cry-c is-known" style="grid-area:3/6">3</span><span class="cry-c cry-sign" style="grid-area:4/2">−</span><span class="cry-c is-known" style="grid-area:4/3">3</span><span class="cry-c is-known" style="grid-area:4/4">1</span><span class="cry-c is-known" style="grid-area:4/5">5</span><span class="cry-c is-known" style="grid-area:4/6">6</span><span class="cry-line" style="grid-area:4/3/auto/span 4"></span><span class="cry-c is-known" style="grid-area:5/4">1</span><span class="cry-c is-known" style="grid-area:5/5">2</span><span class="cry-c is-known" style="grid-area:5/6">7</span><span class="cry-c is-known" style="grid-area:5/7">7</span><span class="cry-c cry-sign" style="grid-area:6/3">−</span><span class="cry-c is-known" style="grid-area:6/4">1</span><span class="cry-c is-known" style="grid-area:6/5">0</span><span class="cry-c is-known" style="grid-area:6/6">5</span><span class="cry-c is-known" style="grid-area:6/7">2</span><span class="cry-line" style="grid-area:6/4/auto/span 4"></span><span class="cry-c is-known" style="grid-area:7/5">2</span><span class="cry-c is-known" style="grid-area:7/6">2</span><span class="cry-c is-known" style="grid-area:7/7">5</span></div>

    <div class="cry-keys" dir="ltr" role="img" aria-label="האות של כל ספרה. הספרה החסרה היא 9"><span class="cry-k"><b>0</b><i>י</i></span><span class="cry-k"><b>1</b><i>ת</i></span><span class="cry-k"><b>2</b><i>ו</i></span><span class="cry-k"><b>3</b><i>ע</i></span><span class="cry-k"><b>4</b><i>ם</i></span><span class="cry-k"><b>5</b><i>ק</i></span><span class="cry-k"><b>6</b><i>צ</i></span><span class="cry-k"><b>7</b><i>ה</i></span><span class="cry-k"><b>8</b><i>ג</i></span><span class="cry-k is-miss"><b>9</b><i>–</i></span></div>

    <!-- /gen -->

    #### למה זה נכון { .sol-proof }

    **הפתרון מתאים.** עד עכשיו השתמשנו רק בחיסורים. הכפל הוא בדיקה נפרדת :

    \[
    \begin{aligned}
    7 \cdot 526 &= 3682 \\
    6 \cdot 526 &= 3156 \\
    2 \cdot 526 &= 1052 \\
    762 \cdot 526 + 225 &= 401037
    \end{aligned}
    \]

    **הפתרון יחיד.** בכל צעד הוכחנו שכל אפשרות אחרת נפסלת, ולכן אין הצבה נוספת שמתאימה.

---

### סעיף ב – גדי אייזנקוט

אותם כללים, תרגיל ארוך יותר : המספר "אייזנקוט" מחולק במספר "גדי". גם כאן יש תשע אותיות, וגם
כאן ספרה אחת חסרה. האותיות לא קשורות לסעיף א.

<!-- gen 16 -->

<div class="cry-fig" dir="ltr" role="img" aria-label="החילוק הארוך של סעיף ב, באותיות"><span class="cry-c" style="grid-area:1/2">ט</span><span class="cry-c" style="grid-area:1/3">ו</span><span class="cry-c" style="grid-area:1/4">ק</span><span class="cry-c" style="grid-area:1/5">נ</span><span class="cry-c" style="grid-area:1/6">ז</span><span class="cry-c" style="grid-area:1/7">י</span><span class="cry-c" style="grid-area:1/8">י</span><span class="cry-c" style="grid-area:1/9">א</span><span class="cry-box" style="grid-area:1/11/auto/span 5"></span><span class="cry-c" style="grid-area:1/11">י</span><span class="cry-c" style="grid-area:1/12">ד</span><span class="cry-c" style="grid-area:1/13">ג</span><span class="cry-c" style="grid-area:2/11">ט</span><span class="cry-c" style="grid-area:2/12">א</span><span class="cry-c" style="grid-area:2/13">ד</span><span class="cry-c" style="grid-area:2/14">ג</span><span class="cry-c" style="grid-area:2/15">ד</span><span class="cry-c cry-sign" style="grid-area:2/1">−</span><span class="cry-c" style="grid-area:2/3">י</span><span class="cry-c" style="grid-area:2/4">ד</span><span class="cry-c" style="grid-area:2/5">ג</span><span class="cry-line" style="grid-area:2/2/auto/span 4"></span><span class="cry-c" style="grid-area:3/3">א</span><span class="cry-c" style="grid-area:3/4">ק</span><span class="cry-c" style="grid-area:3/5">א</span><span class="cry-c" style="grid-area:3/6">ז</span><span class="cry-c cry-sign" style="grid-area:4/2">−</span><span class="cry-c" style="grid-area:4/3">ו</span><span class="cry-c" style="grid-area:4/4">נ</span><span class="cry-c" style="grid-area:4/5">י</span><span class="cry-c" style="grid-area:4/6">ק</span><span class="cry-line" style="grid-area:4/3/auto/span 4"></span><span class="cry-c" style="grid-area:5/4">י</span><span class="cry-c" style="grid-area:5/5">ג</span><span class="cry-c" style="grid-area:5/6">י</span><span class="cry-c" style="grid-area:5/7">י</span><span class="cry-c cry-sign" style="grid-area:6/3">−</span><span class="cry-c" style="grid-area:6/4">י</span><span class="cry-c" style="grid-area:6/5">ז</span><span class="cry-c" style="grid-area:6/6">ג</span><span class="cry-c" style="grid-area:6/7">נ</span><span class="cry-line" style="grid-area:6/4/auto/span 4"></span><span class="cry-c" style="grid-area:7/5">ג</span><span class="cry-c" style="grid-area:7/6">ט</span><span class="cry-c" style="grid-area:7/7">ו</span><span class="cry-c" style="grid-area:7/8">י</span><span class="cry-c cry-sign" style="grid-area:8/4">−</span><span class="cry-c" style="grid-area:8/5">א</span><span class="cry-c" style="grid-area:8/6">ק</span><span class="cry-c" style="grid-area:8/7">ג</span><span class="cry-c" style="grid-area:8/8">ד</span><span class="cry-line" style="grid-area:8/5/auto/span 4"></span><span class="cry-c" style="grid-area:9/6">י</span><span class="cry-c" style="grid-area:9/7">ג</span><span class="cry-c" style="grid-area:9/8">ד</span><span class="cry-c" style="grid-area:9/9">א</span><span class="cry-c cry-sign" style="grid-area:10/5">−</span><span class="cry-c" style="grid-area:10/6">י</span><span class="cry-c" style="grid-area:10/7">ז</span><span class="cry-c" style="grid-area:10/8">ג</span><span class="cry-c" style="grid-area:10/9">נ</span><span class="cry-line" style="grid-area:10/6/auto/span 4"></span><span class="cry-c" style="grid-area:11/7">ג</span><span class="cry-c" style="grid-area:11/8">ק</span><span class="cry-c" style="grid-area:11/9">נ</span></div>

<!-- /gen -->

**מהי הספרה של כל אות, ואיזו ספרה חסרה?**

??? tip "רמז 1"
    השוו את השורה השנייה בחילוק למחלק. מה זה אומר על הספרה הראשונה של המנה?

??? tip "רמז 2"
    שוב חפשו אות שחוזרת פעמיים באותה עמודה. יש כאלה במאות של חיסור 3, בעשרות של חיסור 1
    ובאחדות של חיסור 4.

<div class="explorer" data-kind="letterdiv" data-part="b"></div>

??? success "פתרון סעיף ב"
    !!! answer "תשובה בקצרה"
        הספרה החסרה היא **4**. התרגיל הוא 15230886 חלקי 897, המנה היא 16979 והשארית היא 723.

    #### הרעיון { .sol-idea }

    **אותה שיטה, יותר עמודות.** יש כאן חמישה תרגילי חיסור, ולכן יותר מקומות שבהם אות חוזרת באותה
    עמודה :

    <!-- gen 17 -->

    <div class="cry-row"><div class="cry-case"><span class="cry-name"><span>חיסור 1</span></span><div class="cry-fig cry-small" dir="ltr" role="img" aria-label="תרגיל חיסור 1, עמודה אחרי עמודה"><span class="cry-c cry-place" style="grid-area:1/5">אחדות</span><span class="cry-c cry-place" style="grid-area:1/4">עשרות</span><span class="cry-c cry-place" style="grid-area:1/3">מאות</span><span class="cry-c cry-place" style="grid-area:1/2">אלפים</span><span class="cry-c" style="grid-area:3/5">נ</span><span class="cry-c" style="grid-area:3/4">ק</span><span class="cry-c" style="grid-area:3/3">ו</span><span class="cry-c" style="grid-area:3/2">ט</span><span class="cry-c" style="grid-area:4/5">ג</span><span class="cry-c" style="grid-area:4/4">ד</span><span class="cry-c" style="grid-area:4/3">י</span><span class="cry-c" style="grid-area:5/5">א</span><span class="cry-c" style="grid-area:5/4">ק</span><span class="cry-c" style="grid-area:5/3">א</span><span class="cry-c cry-sign" style="grid-area:4/1">−</span><span class="cry-line" style="grid-area:4/2/auto/span 4"></span></div></div><div class="cry-case"><span class="cry-name"><span>חיסור 2</span></span><div class="cry-fig cry-small" dir="ltr" role="img" aria-label="תרגיל חיסור 2, עמודה אחרי עמודה"><span class="cry-c cry-place" style="grid-area:1/5">אחדות</span><span class="cry-c cry-place" style="grid-area:1/4">עשרות</span><span class="cry-c cry-place" style="grid-area:1/3">מאות</span><span class="cry-c cry-place" style="grid-area:1/2">אלפים</span><span class="cry-c" style="grid-area:3/5">ז</span><span class="cry-c" style="grid-area:3/4">א</span><span class="cry-c" style="grid-area:3/3">ק</span><span class="cry-c" style="grid-area:3/2">א</span><span class="cry-c" style="grid-area:4/5">ק</span><span class="cry-c" style="grid-area:4/4">י</span><span class="cry-c" style="grid-area:4/3">נ</span><span class="cry-c" style="grid-area:4/2">ו</span><span class="cry-c" style="grid-area:5/5">י</span><span class="cry-c" style="grid-area:5/4">ג</span><span class="cry-c" style="grid-area:5/3">י</span><span class="cry-c cry-sign" style="grid-area:4/1">−</span><span class="cry-line" style="grid-area:4/2/auto/span 4"></span></div></div><div class="cry-case"><span class="cry-name"><span>חיסור 3</span></span><div class="cry-fig cry-small" dir="ltr" role="img" aria-label="תרגיל חיסור 3, עמודה אחרי עמודה"><span class="cry-c cry-place" style="grid-area:1/5">אחדות</span><span class="cry-c cry-place" style="grid-area:1/4">עשרות</span><span class="cry-c cry-place" style="grid-area:1/3">מאות</span><span class="cry-c cry-place" style="grid-area:1/2">אלפים</span><span class="cry-c" style="grid-area:3/5">י</span><span class="cry-c" style="grid-area:3/4">י</span><span class="cry-c" style="grid-area:3/3">ג</span><span class="cry-c" style="grid-area:3/2">י</span><span class="cry-c" style="grid-area:4/5">נ</span><span class="cry-c" style="grid-area:4/4">ג</span><span class="cry-c" style="grid-area:4/3">ז</span><span class="cry-c" style="grid-area:4/2">י</span><span class="cry-c" style="grid-area:5/5">ו</span><span class="cry-c" style="grid-area:5/4">ט</span><span class="cry-c" style="grid-area:5/3">ג</span><span class="cry-c cry-sign" style="grid-area:4/1">−</span><span class="cry-line" style="grid-area:4/2/auto/span 4"></span></div></div><div class="cry-case"><span class="cry-name"><span>חיסור 4</span></span><div class="cry-fig cry-small" dir="ltr" role="img" aria-label="תרגיל חיסור 4, עמודה אחרי עמודה"><span class="cry-c cry-place" style="grid-area:1/5">אחדות</span><span class="cry-c cry-place" style="grid-area:1/4">עשרות</span><span class="cry-c cry-place" style="grid-area:1/3">מאות</span><span class="cry-c cry-place" style="grid-area:1/2">אלפים</span><span class="cry-c" style="grid-area:3/5">י</span><span class="cry-c" style="grid-area:3/4">ו</span><span class="cry-c" style="grid-area:3/3">ט</span><span class="cry-c" style="grid-area:3/2">ג</span><span class="cry-c" style="grid-area:4/5">ד</span><span class="cry-c" style="grid-area:4/4">ג</span><span class="cry-c" style="grid-area:4/3">ק</span><span class="cry-c" style="grid-area:4/2">א</span><span class="cry-c" style="grid-area:5/5">ד</span><span class="cry-c" style="grid-area:5/4">ג</span><span class="cry-c" style="grid-area:5/3">י</span><span class="cry-c cry-sign" style="grid-area:4/1">−</span><span class="cry-line" style="grid-area:4/2/auto/span 4"></span></div></div><div class="cry-case"><span class="cry-name"><span>חיסור 5</span></span><div class="cry-fig cry-small" dir="ltr" role="img" aria-label="תרגיל חיסור 5, עמודה אחרי עמודה"><span class="cry-c cry-place" style="grid-area:1/5">אחדות</span><span class="cry-c cry-place" style="grid-area:1/4">עשרות</span><span class="cry-c cry-place" style="grid-area:1/3">מאות</span><span class="cry-c cry-place" style="grid-area:1/2">אלפים</span><span class="cry-c" style="grid-area:3/5">א</span><span class="cry-c" style="grid-area:3/4">ד</span><span class="cry-c" style="grid-area:3/3">ג</span><span class="cry-c" style="grid-area:3/2">י</span><span class="cry-c" style="grid-area:4/5">נ</span><span class="cry-c" style="grid-area:4/4">ג</span><span class="cry-c" style="grid-area:4/3">ז</span><span class="cry-c" style="grid-area:4/2">י</span><span class="cry-c" style="grid-area:5/5">נ</span><span class="cry-c" style="grid-area:5/4">ק</span><span class="cry-c" style="grid-area:5/3">ג</span><span class="cry-c cry-sign" style="grid-area:4/1">−</span><span class="cry-line" style="grid-area:4/2/auto/span 4"></span></div></div></div>

    <!-- /gen -->

    ארבע האותיות הראשונות נמצאות כל אחת מעמודה אחת או משורה אחת. רק בצעד 5 צריך לחבר כמה עמודות.

    #### השלבים { .sol-steps }

    <div class="steps" markdown>

    1. **האות ט היא 1.** המכפלה הראשונה היא "גדי", כלומר המחלק עצמו. רק כפל ב-1 מחזיר את אותו מספר,
       ולכן הספרה הראשונה של המנה היא **<bdo dir="ltr">ט = 1</bdo>**.

    2. **האות ז היא 0.** מסתכלים על המאות של חיסור 3 : מתחילים מ-ג, מחסירים ז, ומקבלים שוב ג.

        <!-- gen 18 -->

        <div class="cry-row"><div class="cry-case"><span class="cry-name"><span>חיסור 3</span></span><div class="cry-fig cry-small" dir="ltr" role="img" aria-label="תרגיל חיסור 3, עמודה אחרי עמודה"><span class="cry-c cry-place" style="grid-area:1/5">אחדות</span><span class="cry-c cry-place" style="grid-area:1/4">עשרות</span><span class="cry-c cry-place" style="grid-area:1/3">מאות</span><span class="cry-c cry-place" style="grid-area:1/2">אלפים</span><span class="cry-c" style="grid-area:3/5">י</span><span class="cry-c" style="grid-area:3/4">י</span><span class="cry-c is-on" style="grid-area:3/3">ג</span><span class="cry-c is-on" style="grid-area:3/2">י</span><span class="cry-c" style="grid-area:4/5">נ</span><span class="cry-c" style="grid-area:4/4">ג</span><span class="cry-c is-on" style="grid-area:4/3">ז</span><span class="cry-c is-on" style="grid-area:4/2">י</span><span class="cry-c" style="grid-area:5/5">ו</span><span class="cry-c is-known" style="grid-area:5/4">1</span><span class="cry-c is-on" style="grid-area:5/3">ג</span><span class="cry-c is-on" style="grid-area:5/2"></span><span class="cry-c cry-sign" style="grid-area:4/1">−</span><span class="cry-line" style="grid-area:4/2/auto/span 4"></span></div></div></div>

        <!-- /gen -->

        - **ירדו 10, נפסל :** באלפים <bdo dir="ltr">י − י = 0</bdo>, ואין ממה להלוות.
        - **ירד 0, נשאר :** לכן **<bdo dir="ltr">ז = 0</bdo>**, והמאות גם לא הלוו 1 לעשרות.

    3. **האות ד היא 9.** מסתכלים על העשרות של חיסור 1 : מתחילים מ-ק ומקבלים שוב ק, ולכן ירדו 0 או 10.

        <!-- gen 19 -->

        <div class="cry-row"><div class="cry-case is-bad"><span class="cry-name"><span>חיסור 1, אם <bdo dir="ltr">ד = 0</bdo></span><b>✗ נפסל</b></span><div class="cry-fig cry-small" dir="ltr" role="img" aria-label="תרגיל חיסור 1, עמודה אחרי עמודה"><span class="cry-c cry-place" style="grid-area:1/5">אחדות</span><span class="cry-c cry-place" style="grid-area:1/4">עשרות</span><span class="cry-c cry-place" style="grid-area:1/3">מאות</span><span class="cry-c cry-place" style="grid-area:1/2">אלפים</span><span class="cry-c" style="grid-area:3/5">נ</span><span class="cry-c is-on" style="grid-area:3/4">ק</span><span class="cry-c" style="grid-area:3/3">ו</span><span class="cry-c is-known" style="grid-area:3/2">1</span><span class="cry-c" style="grid-area:4/5">ג</span><span class="cry-c is-try is-on" style="grid-area:4/4">0</span><span class="cry-c" style="grid-area:4/3">י</span><span class="cry-c" style="grid-area:5/5">א</span><span class="cry-c is-on" style="grid-area:5/4">ק</span><span class="cry-c" style="grid-area:5/3">א</span><span class="cry-c cry-sign" style="grid-area:4/1">−</span><span class="cry-line" style="grid-area:4/2/auto/span 4"></span></div></div><div class="cry-case is-ok"><span class="cry-name"><span>חיסור 1, אם <bdo dir="ltr">ד = 9</bdo></span><b>✓ מתאים</b></span><div class="cry-fig cry-small" dir="ltr" role="img" aria-label="תרגיל חיסור 1, עמודה אחרי עמודה"><span class="cry-c cry-place" style="grid-area:1/5">אחדות</span><span class="cry-c cry-place" style="grid-area:1/4">עשרות</span><span class="cry-c cry-place" style="grid-area:1/3">מאות</span><span class="cry-c cry-place" style="grid-area:1/2">אלפים</span><span class="cry-c cry-lent" style="grid-area:2/5">+10</span><span class="cry-c cry-lent" style="grid-area:2/4">+10<br>−1</span><span class="cry-c cry-lent" style="grid-area:2/3">−1</span><span class="cry-c" style="grid-area:3/5">נ</span><span class="cry-c is-on" style="grid-area:3/4">ק</span><span class="cry-c" style="grid-area:3/3">ו</span><span class="cry-c is-known" style="grid-area:3/2">1</span><span class="cry-c" style="grid-area:4/5">ג</span><span class="cry-c is-try is-on" style="grid-area:4/4">9</span><span class="cry-c" style="grid-area:4/3">י</span><span class="cry-c" style="grid-area:5/5">א</span><span class="cry-c is-on" style="grid-area:5/4">ק</span><span class="cry-c" style="grid-area:5/3">א</span><span class="cry-c cry-sign" style="grid-area:4/1">−</span><span class="cry-line" style="grid-area:4/2/auto/span 4"></span></div></div></div>

        <!-- /gen -->

        - **ירד 0, נפסל :** אז ד היא 0, אבל 0 כבר תפוסה על ידי ז.
        - **ירדו 10, נשאר :** ד לבדה היא לכל היותר 9, ולכן ירד גם 1 שהולווה לאחדות : <bdo dir="ltr">ד + 1 = 10</bdo>,
          כלומר **<bdo dir="ltr">ד = 9</bdo>**.

    4. **האות י היא 8.** מסתכלים על האחדות של חיסור 4 : מ-י מחסירים 9 ומקבלים 9.

        <!-- gen 20 -->

        <div class="cry-row"><div class="cry-case is-bad"><span class="cry-name"><span>חיסור 4, האחדות לא לוו</span><b>✗ נפסל</b></span><div class="cry-fig cry-small" dir="ltr" role="img" aria-label="תרגיל חיסור 4, עמודה אחרי עמודה"><span class="cry-c cry-place" style="grid-area:1/5">אחדות</span><span class="cry-c cry-place" style="grid-area:1/4">עשרות</span><span class="cry-c cry-place" style="grid-area:1/3">מאות</span><span class="cry-c cry-place" style="grid-area:1/2">אלפים</span><span class="cry-c is-try is-on" style="grid-area:3/5">18</span><span class="cry-c" style="grid-area:3/4">ו</span><span class="cry-c is-known" style="grid-area:3/3">1</span><span class="cry-c" style="grid-area:3/2">ג</span><span class="cry-c is-known is-on" style="grid-area:4/5">9</span><span class="cry-c" style="grid-area:4/4">ג</span><span class="cry-c" style="grid-area:4/3">ק</span><span class="cry-c" style="grid-area:4/2">א</span><span class="cry-c is-known is-on" style="grid-area:5/5">9</span><span class="cry-c" style="grid-area:5/4">ג</span><span class="cry-c is-try" style="grid-area:5/3">18</span><span class="cry-c cry-sign" style="grid-area:4/1">−</span><span class="cry-line" style="grid-area:4/2/auto/span 4"></span></div></div><div class="cry-case is-ok"><span class="cry-name"><span>חיסור 4, האחדות לוו 10</span><b>✓ מתאים</b></span><div class="cry-fig cry-small" dir="ltr" role="img" aria-label="תרגיל חיסור 4, עמודה אחרי עמודה"><span class="cry-c cry-place" style="grid-area:1/5">אחדות</span><span class="cry-c cry-place" style="grid-area:1/4">עשרות</span><span class="cry-c cry-place" style="grid-area:1/3">מאות</span><span class="cry-c cry-place" style="grid-area:1/2">אלפים</span><span class="cry-c cry-lent" style="grid-area:2/5">+10</span><span class="cry-c cry-lent" style="grid-area:2/4">−1</span><span class="cry-c is-try is-on" style="grid-area:3/5">8</span><span class="cry-c" style="grid-area:3/4">ו</span><span class="cry-c is-known" style="grid-area:3/3">1</span><span class="cry-c" style="grid-area:3/2">ג</span><span class="cry-c is-known is-on" style="grid-area:4/5">9</span><span class="cry-c" style="grid-area:4/4">ג</span><span class="cry-c" style="grid-area:4/3">ק</span><span class="cry-c" style="grid-area:4/2">א</span><span class="cry-c is-known is-on" style="grid-area:5/5">9</span><span class="cry-c" style="grid-area:5/4">ג</span><span class="cry-c is-try" style="grid-area:5/3">8</span><span class="cry-c cry-sign" style="grid-area:4/1">−</span><span class="cry-line" style="grid-area:4/2/auto/span 4"></span></div></div></div>

        <!-- /gen -->

        - **האחדות לא לוו, נפסל :** <bdo dir="ltr">י − 9 = 9</bdo>, כלומר י היא 18. זו לא ספרה.
        - **האחדות לוו 10, נשאר :** <bdo dir="ltr">10 + י − 9 = 9</bdo>, ולכן **<bdo dir="ltr">י = 8</bdo>**.

    5. **האותיות ג, ו ו-נ הן 7, 5 ו-3.** מסתכלים על העשרות של חיסור 3 : מ-8 מגיעים ל-1, כלומר ירדו 7.
       שוב יש שתי דרכים :

        <!-- gen 21 -->

        <div class="cry-row"><div class="cry-case"><span class="cry-name"><span>חיסור 3, העשרות הלוו 1</span></span><div class="cry-fig cry-small" dir="ltr" role="img" aria-label="תרגיל חיסור 3, עמודה אחרי עמודה"><span class="cry-c cry-place" style="grid-area:1/5">אחדות</span><span class="cry-c cry-place" style="grid-area:1/4">עשרות</span><span class="cry-c cry-place" style="grid-area:1/3">מאות</span><span class="cry-c cry-place" style="grid-area:1/2">אלפים</span><span class="cry-c cry-lent" style="grid-area:2/5">+10</span><span class="cry-c cry-lent" style="grid-area:2/4">−1</span><span class="cry-c is-known" style="grid-area:3/5">8</span><span class="cry-c is-known is-on" style="grid-area:3/4">8</span><span class="cry-c is-try" style="grid-area:3/3">6</span><span class="cry-c is-known" style="grid-area:3/2">8</span><span class="cry-c" style="grid-area:4/5">נ</span><span class="cry-c is-try is-on" style="grid-area:4/4">6</span><span class="cry-c is-known" style="grid-area:4/3">0</span><span class="cry-c is-known" style="grid-area:4/2">8</span><span class="cry-c" style="grid-area:5/5">ו</span><span class="cry-c is-known is-on" style="grid-area:5/4">1</span><span class="cry-c is-try" style="grid-area:5/3">6</span><span class="cry-c cry-sign" style="grid-area:4/1">−</span><span class="cry-line" style="grid-area:4/2/auto/span 4"></span></div></div><div class="cry-case"><span class="cry-name"><span>חיסור 3, העשרות לא הלוו</span></span><div class="cry-fig cry-small" dir="ltr" role="img" aria-label="תרגיל חיסור 3, עמודה אחרי עמודה"><span class="cry-c cry-place" style="grid-area:1/5">אחדות</span><span class="cry-c cry-place" style="grid-area:1/4">עשרות</span><span class="cry-c cry-place" style="grid-area:1/3">מאות</span><span class="cry-c cry-place" style="grid-area:1/2">אלפים</span><span class="cry-c is-known" style="grid-area:3/5">8</span><span class="cry-c is-known is-on" style="grid-area:3/4">8</span><span class="cry-c is-try" style="grid-area:3/3">7</span><span class="cry-c is-known" style="grid-area:3/2">8</span><span class="cry-c" style="grid-area:4/5">נ</span><span class="cry-c is-try is-on" style="grid-area:4/4">7</span><span class="cry-c is-known" style="grid-area:4/3">0</span><span class="cry-c is-known" style="grid-area:4/2">8</span><span class="cry-c" style="grid-area:5/5">ו</span><span class="cry-c is-known is-on" style="grid-area:5/4">1</span><span class="cry-c is-try" style="grid-area:5/3">7</span><span class="cry-c cry-sign" style="grid-area:4/1">−</span><span class="cry-line" style="grid-area:4/2/auto/span 4"></span></div></div></div>

        <!-- /gen -->

        - **העשרות הלוו 1 לאחדות :** <bdo dir="ltr">8 − 1 − ג = 1</bdo>, ולכן <bdo dir="ltr">ג = 6</bdo>.
        - **העשרות לא הלוו :** <bdo dir="ltr">8 − ג = 1</bdo>, ולכן <bdo dir="ltr">ג = 7</bdo>.

        לכל אפשרות מחשבים את ו, מהעשרות של חיסור 4. האחדות שם לוו 10, ולכן <bdo dir="ltr">ו − 1 − ג</bdo> מסתיים ב-ג,
        ו-ו היא הספרה האחרונה של <bdo dir="ltr">2 · ג + 1</bdo> :

        <!-- gen 22 -->

        <div class="cry-row"><div class="cry-case"><span class="cry-name"><span>חיסור 4, אם <bdo dir="ltr">ג = 6</bdo> ו-<bdo dir="ltr">ו = 3</bdo></span></span><div class="cry-fig cry-small" dir="ltr" role="img" aria-label="תרגיל חיסור 4, עמודה אחרי עמודה"><span class="cry-c cry-place" style="grid-area:1/5">אחדות</span><span class="cry-c cry-place" style="grid-area:1/4">עשרות</span><span class="cry-c cry-place" style="grid-area:1/3">מאות</span><span class="cry-c cry-place" style="grid-area:1/2">אלפים</span><span class="cry-c cry-lent" style="grid-area:2/5">+10</span><span class="cry-c cry-lent" style="grid-area:2/4">+10<br>−1</span><span class="cry-c cry-lent" style="grid-area:2/3">−1</span><span class="cry-c is-known" style="grid-area:3/5">8</span><span class="cry-c is-try is-on" style="grid-area:3/4">3</span><span class="cry-c is-known" style="grid-area:3/3">1</span><span class="cry-c is-try" style="grid-area:3/2">6</span><span class="cry-c is-known" style="grid-area:4/5">9</span><span class="cry-c is-try is-on" style="grid-area:4/4">6</span><span class="cry-c" style="grid-area:4/3">ק</span><span class="cry-c" style="grid-area:4/2">א</span><span class="cry-c is-known" style="grid-area:5/5">9</span><span class="cry-c is-try is-on" style="grid-area:5/4">6</span><span class="cry-c is-known" style="grid-area:5/3">8</span><span class="cry-c cry-sign" style="grid-area:4/1">−</span><span class="cry-line" style="grid-area:4/2/auto/span 4"></span></div></div><div class="cry-case"><span class="cry-name"><span>חיסור 4, אם <bdo dir="ltr">ג = 7</bdo> ו-<bdo dir="ltr">ו = 5</bdo></span></span><div class="cry-fig cry-small" dir="ltr" role="img" aria-label="תרגיל חיסור 4, עמודה אחרי עמודה"><span class="cry-c cry-place" style="grid-area:1/5">אחדות</span><span class="cry-c cry-place" style="grid-area:1/4">עשרות</span><span class="cry-c cry-place" style="grid-area:1/3">מאות</span><span class="cry-c cry-place" style="grid-area:1/2">אלפים</span><span class="cry-c cry-lent" style="grid-area:2/5">+10</span><span class="cry-c cry-lent" style="grid-area:2/4">+10<br>−1</span><span class="cry-c cry-lent" style="grid-area:2/3">−1</span><span class="cry-c is-known" style="grid-area:3/5">8</span><span class="cry-c is-try is-on" style="grid-area:3/4">5</span><span class="cry-c is-known" style="grid-area:3/3">1</span><span class="cry-c is-try" style="grid-area:3/2">7</span><span class="cry-c is-known" style="grid-area:4/5">9</span><span class="cry-c is-try is-on" style="grid-area:4/4">7</span><span class="cry-c" style="grid-area:4/3">ק</span><span class="cry-c" style="grid-area:4/2">א</span><span class="cry-c is-known" style="grid-area:5/5">9</span><span class="cry-c is-try is-on" style="grid-area:5/4">7</span><span class="cry-c is-known" style="grid-area:5/3">8</span><span class="cry-c cry-sign" style="grid-area:4/1">−</span><span class="cry-line" style="grid-area:4/2/auto/span 4"></span></div></div></div>

        <!-- /gen -->

        - **אם ג היא 6 :** <bdo dir="ltr">2 · 6 + 1 = 13</bdo>, ולכן <bdo dir="ltr">ו = 3</bdo>.
        - **אם ג היא 7 :** <bdo dir="ltr">2 · 7 + 1 = 15</bdo>, ולכן <bdo dir="ltr">ו = 5</bdo>.

        עכשיו האחדות של חיסור 3 מכריעות. מ-8 מחסירים נ ומקבלים ו :

        <!-- gen 23 -->

        <div class="cry-row"><div class="cry-case is-bad"><span class="cry-name"><span>חיסור 3, אם <bdo dir="ltr">ג = 6</bdo> ו-<bdo dir="ltr">ו = 3</bdo> ו-<bdo dir="ltr">נ = 15</bdo></span><b>✗ נפסל</b></span><div class="cry-fig cry-small" dir="ltr" role="img" aria-label="תרגיל חיסור 3, עמודה אחרי עמודה"><span class="cry-c cry-place" style="grid-area:1/5">אחדות</span><span class="cry-c cry-place" style="grid-area:1/4">עשרות</span><span class="cry-c cry-place" style="grid-area:1/3">מאות</span><span class="cry-c cry-place" style="grid-area:1/2">אלפים</span><span class="cry-c cry-lent" style="grid-area:2/5">+10</span><span class="cry-c cry-lent" style="grid-area:2/4">−1</span><span class="cry-c is-known is-on" style="grid-area:3/5">8</span><span class="cry-c is-known" style="grid-area:3/4">8</span><span class="cry-c is-try" style="grid-area:3/3">6</span><span class="cry-c is-known" style="grid-area:3/2">8</span><span class="cry-c is-try is-on" style="grid-area:4/5">15</span><span class="cry-c is-try" style="grid-area:4/4">6</span><span class="cry-c is-known" style="grid-area:4/3">0</span><span class="cry-c is-known" style="grid-area:4/2">8</span><span class="cry-c is-try is-on" style="grid-area:5/5">3</span><span class="cry-c is-known" style="grid-area:5/4">1</span><span class="cry-c is-try" style="grid-area:5/3">6</span><span class="cry-c cry-sign" style="grid-area:4/1">−</span><span class="cry-line" style="grid-area:4/2/auto/span 4"></span></div></div><div class="cry-case is-ok"><span class="cry-name"><span>חיסור 3, אם <bdo dir="ltr">ג = 7</bdo> ו-<bdo dir="ltr">ו = 5</bdo> ו-<bdo dir="ltr">נ = 3</bdo></span><b>✓ מתאים</b></span><div class="cry-fig cry-small" dir="ltr" role="img" aria-label="תרגיל חיסור 3, עמודה אחרי עמודה"><span class="cry-c cry-place" style="grid-area:1/5">אחדות</span><span class="cry-c cry-place" style="grid-area:1/4">עשרות</span><span class="cry-c cry-place" style="grid-area:1/3">מאות</span><span class="cry-c cry-place" style="grid-area:1/2">אלפים</span><span class="cry-c is-known is-on" style="grid-area:3/5">8</span><span class="cry-c is-known" style="grid-area:3/4">8</span><span class="cry-c is-try" style="grid-area:3/3">7</span><span class="cry-c is-known" style="grid-area:3/2">8</span><span class="cry-c is-try is-on" style="grid-area:4/5">3</span><span class="cry-c is-try" style="grid-area:4/4">7</span><span class="cry-c is-known" style="grid-area:4/3">0</span><span class="cry-c is-known" style="grid-area:4/2">8</span><span class="cry-c is-try is-on" style="grid-area:5/5">5</span><span class="cry-c is-known" style="grid-area:5/4">1</span><span class="cry-c is-try" style="grid-area:5/3">7</span><span class="cry-c cry-sign" style="grid-area:4/1">−</span><span class="cry-line" style="grid-area:4/2/auto/span 4"></span></div></div></div>

        <!-- /gen -->

        - **אם ג היא 6, נפסל :** האחדות לוו 10, ולכן <bdo dir="ltr">18 − נ = 3</bdo> ו-נ היא 15. זו לא ספרה.
        - **אם ג היא 7, נשאר :** <bdo dir="ltr">8 − נ = 5</bdo>. לכן **<bdo dir="ltr">ג = 7</bdo>**, **<bdo dir="ltr">ו = 5</bdo>** ו-**<bdo dir="ltr">נ = 3</bdo>**.

    6. **האות א היא 6.** מסתכלים על האחדות של חיסור 1. מצעד 3 ידוע שהן לוו 10 :
       <bdo dir="ltr">10 + 3 − 7 = א</bdo>, כלומר **<bdo dir="ltr">א = 6</bdo>**.

        <!-- gen 24 -->

        <div class="cry-row"><div class="cry-case"><span class="cry-name"><span>חיסור 1</span></span><div class="cry-fig cry-small" dir="ltr" role="img" aria-label="תרגיל חיסור 1, עמודה אחרי עמודה"><span class="cry-c cry-place" style="grid-area:1/5">אחדות</span><span class="cry-c cry-place" style="grid-area:1/4">עשרות</span><span class="cry-c cry-place" style="grid-area:1/3">מאות</span><span class="cry-c cry-place" style="grid-area:1/2">אלפים</span><span class="cry-c cry-lent" style="grid-area:2/5">+10</span><span class="cry-c cry-lent" style="grid-area:2/4">+10<br>−1</span><span class="cry-c cry-lent" style="grid-area:2/3">−1</span><span class="cry-c is-known is-on" style="grid-area:3/5">3</span><span class="cry-c" style="grid-area:3/4">ק</span><span class="cry-c is-known" style="grid-area:3/3">5</span><span class="cry-c is-known" style="grid-area:3/2">1</span><span class="cry-c is-known is-on" style="grid-area:4/5">7</span><span class="cry-c is-known" style="grid-area:4/4">9</span><span class="cry-c is-known" style="grid-area:4/3">8</span><span class="cry-c is-on" style="grid-area:5/5">א</span><span class="cry-c" style="grid-area:5/4">ק</span><span class="cry-c" style="grid-area:5/3">א</span><span class="cry-c cry-sign" style="grid-area:4/1">−</span><span class="cry-line" style="grid-area:4/2/auto/span 4"></span></div></div></div>

        <!-- /gen -->

    7. **האות ק היא 2.** מסתכלים על חיסור 5. באחדות <bdo dir="ltr">6 − 3 = 3</bdo>, בלי הלוואה. לכן בעשרות
       <bdo dir="ltr">9 − 7 = ק</bdo>, כלומר **<bdo dir="ltr">ק = 2</bdo>**.

        <!-- gen 25 -->

        <div class="cry-row"><div class="cry-case"><span class="cry-name"><span>חיסור 5</span></span><div class="cry-fig cry-small" dir="ltr" role="img" aria-label="תרגיל חיסור 5, עמודה אחרי עמודה"><span class="cry-c cry-place" style="grid-area:1/5">אחדות</span><span class="cry-c cry-place" style="grid-area:1/4">עשרות</span><span class="cry-c cry-place" style="grid-area:1/3">מאות</span><span class="cry-c cry-place" style="grid-area:1/2">אלפים</span><span class="cry-c is-known is-on" style="grid-area:3/5">6</span><span class="cry-c is-known is-on" style="grid-area:3/4">9</span><span class="cry-c is-known" style="grid-area:3/3">7</span><span class="cry-c is-known" style="grid-area:3/2">8</span><span class="cry-c is-known is-on" style="grid-area:4/5">3</span><span class="cry-c is-known is-on" style="grid-area:4/4">7</span><span class="cry-c is-known" style="grid-area:4/3">0</span><span class="cry-c is-known" style="grid-area:4/2">8</span><span class="cry-c is-known is-on" style="grid-area:5/5">3</span><span class="cry-c is-on" style="grid-area:5/4">ק</span><span class="cry-c is-known" style="grid-area:5/3">7</span><span class="cry-c cry-sign" style="grid-area:4/1">−</span><span class="cry-line" style="grid-area:4/2/auto/span 4"></span></div></div></div>

        <!-- /gen -->

    8. **הספרה החסרה.** מצאנו את 0, 1, 2, 3, 5, 6, 7, 8 ו-9. נשארה **4**.

    </div>

    <!-- gen 26 -->

    <div class="cry-fig" dir="ltr" role="img" aria-label="החילוק הארוך של סעיף ב, פתור, בספרות"><span class="cry-c is-known" style="grid-area:1/2">1</span><span class="cry-c is-known" style="grid-area:1/3">5</span><span class="cry-c is-known" style="grid-area:1/4">2</span><span class="cry-c is-known" style="grid-area:1/5">3</span><span class="cry-c is-known" style="grid-area:1/6">0</span><span class="cry-c is-known" style="grid-area:1/7">8</span><span class="cry-c is-known" style="grid-area:1/8">8</span><span class="cry-c is-known" style="grid-area:1/9">6</span><span class="cry-box" style="grid-area:1/11/auto/span 5"></span><span class="cry-c is-known" style="grid-area:1/11">8</span><span class="cry-c is-known" style="grid-area:1/12">9</span><span class="cry-c is-known" style="grid-area:1/13">7</span><span class="cry-c is-known" style="grid-area:2/11">1</span><span class="cry-c is-known" style="grid-area:2/12">6</span><span class="cry-c is-known" style="grid-area:2/13">9</span><span class="cry-c is-known" style="grid-area:2/14">7</span><span class="cry-c is-known" style="grid-area:2/15">9</span><span class="cry-c cry-sign" style="grid-area:2/1">−</span><span class="cry-c is-known" style="grid-area:2/3">8</span><span class="cry-c is-known" style="grid-area:2/4">9</span><span class="cry-c is-known" style="grid-area:2/5">7</span><span class="cry-line" style="grid-area:2/2/auto/span 4"></span><span class="cry-c is-known" style="grid-area:3/3">6</span><span class="cry-c is-known" style="grid-area:3/4">2</span><span class="cry-c is-known" style="grid-area:3/5">6</span><span class="cry-c is-known" style="grid-area:3/6">0</span><span class="cry-c cry-sign" style="grid-area:4/2">−</span><span class="cry-c is-known" style="grid-area:4/3">5</span><span class="cry-c is-known" style="grid-area:4/4">3</span><span class="cry-c is-known" style="grid-area:4/5">8</span><span class="cry-c is-known" style="grid-area:4/6">2</span><span class="cry-line" style="grid-area:4/3/auto/span 4"></span><span class="cry-c is-known" style="grid-area:5/4">8</span><span class="cry-c is-known" style="grid-area:5/5">7</span><span class="cry-c is-known" style="grid-area:5/6">8</span><span class="cry-c is-known" style="grid-area:5/7">8</span><span class="cry-c cry-sign" style="grid-area:6/3">−</span><span class="cry-c is-known" style="grid-area:6/4">8</span><span class="cry-c is-known" style="grid-area:6/5">0</span><span class="cry-c is-known" style="grid-area:6/6">7</span><span class="cry-c is-known" style="grid-area:6/7">3</span><span class="cry-line" style="grid-area:6/4/auto/span 4"></span><span class="cry-c is-known" style="grid-area:7/5">7</span><span class="cry-c is-known" style="grid-area:7/6">1</span><span class="cry-c is-known" style="grid-area:7/7">5</span><span class="cry-c is-known" style="grid-area:7/8">8</span><span class="cry-c cry-sign" style="grid-area:8/4">−</span><span class="cry-c is-known" style="grid-area:8/5">6</span><span class="cry-c is-known" style="grid-area:8/6">2</span><span class="cry-c is-known" style="grid-area:8/7">7</span><span class="cry-c is-known" style="grid-area:8/8">9</span><span class="cry-line" style="grid-area:8/5/auto/span 4"></span><span class="cry-c is-known" style="grid-area:9/6">8</span><span class="cry-c is-known" style="grid-area:9/7">7</span><span class="cry-c is-known" style="grid-area:9/8">9</span><span class="cry-c is-known" style="grid-area:9/9">6</span><span class="cry-c cry-sign" style="grid-area:10/5">−</span><span class="cry-c is-known" style="grid-area:10/6">8</span><span class="cry-c is-known" style="grid-area:10/7">0</span><span class="cry-c is-known" style="grid-area:10/8">7</span><span class="cry-c is-known" style="grid-area:10/9">3</span><span class="cry-line" style="grid-area:10/6/auto/span 4"></span><span class="cry-c is-known" style="grid-area:11/7">7</span><span class="cry-c is-known" style="grid-area:11/8">2</span><span class="cry-c is-known" style="grid-area:11/9">3</span></div>

    <div class="cry-keys" dir="ltr" role="img" aria-label="האות של כל ספרה. הספרה החסרה היא 4"><span class="cry-k"><b>0</b><i>ז</i></span><span class="cry-k"><b>1</b><i>ט</i></span><span class="cry-k"><b>2</b><i>ק</i></span><span class="cry-k"><b>3</b><i>נ</i></span><span class="cry-k is-miss"><b>4</b><i>–</i></span><span class="cry-k"><b>5</b><i>ו</i></span><span class="cry-k"><b>6</b><i>א</i></span><span class="cry-k"><b>7</b><i>ג</i></span><span class="cry-k"><b>8</b><i>י</i></span><span class="cry-k"><b>9</b><i>ד</i></span></div>

    <!-- /gen -->

    #### הקוד { .sol-code }

    הקוד לא מחליף את הפתרון, אלא בודק אותו : הוא מחזיר את **כל** ההצבות שמתאימות, ולכן רשימה
    באורך 1 מוכיחה שהפתרון יחיד. הקלט הוא המילים לפי הסדר : המחולק, המחלק, המנה, ואז השורות
    מלמעלה למטה.

    ```python title="solve" linenums="1" hl_lines="23 24 25 26"
    def columns(words: list[str]) -> list[list[tuple[str, str, str]]]:
        """The columns (top, bottom, result) of every subtraction, units first."""
        dividend, _, quotient, *rows = words
        skipped = len(quotient) - 1
        tops = [dividend[skipped:]] + rows[1:-1:2]   # (1)!
        results = [row[1:] for row in rows[1:-1:2]] + [rows[-1]]   # (2)!
        return [list(zip(top, low.ljust(len(top)), res.ljust(len(top))))
                for top, low, res in zip(tops, rows[::2], results)]


    def solve(words: list[str]) -> list[dict[str, int]]:
        """Every map from letters to different digits that fits the long division."""
        subtractions = columns(words)
        by_column = [c for sub in subtractions for col in sub for c in col if c != " "]
        letters = list(dict.fromkeys(by_column + list("".join(words))))
        first = {word[-1] for word in words}   # (3)!
        found = []

        def fits(digits: dict[str, int]) -> bool:
            for sub in subtractions:
                borrow = 0
                for top, low, res in sub:
                    if not {top, low, res} <= digits.keys():
                        break   # (4)!
                    d = digits[top] - digits[low] - borrow
                    if d % 10 != digits[res]:
                        return False
                    borrow = int(d < 0)
                else:
                    if borrow:
                        return False
            return True

        def number(word: str, digits: dict[str, int]) -> int:
            return int("".join(str(digits[c]) for c in reversed(word)))

        def place(k: int, digits: dict[str, int]) -> None:
            if k == len(letters):
                divisor = number(words[1], digits)
                products = [number(row, digits) for row in words[3::2]]
                if products == [digits[q] * divisor for q in reversed(words[2])]:   # (5)!
                    found.append({c: digits[c] for c in letters})
                return
            used = {digits[c] for c in letters[:k]}
            for value in range(10):
                if value in used or (value == 0 and letters[k] in first):
                    continue
                digits[letters[k]] = value
                if fits(digits):
                    place(k + 1, digits)
                del digits[letters[k]]

        place(0, {" ": 0})   # (6)!
        return found
    ```

    1. האות הראשונה של מילה היא ספרת האחדות. לכן "לדלג" על תחילת המילה פירושו להוריד ספרות מימין.
    2. כל תוצאת ביניים מכילה גם את הספרה שהורדנו. היא לא חלק מהחיסור.
    3. האות האחרונה של כל מילה היא הספרה המובילה, ולכן היא לא 0.
    4. בעמודה הזו עוד חסרה אות, ולכן אי אפשר לבדוק אותה ואת אלה שמשמאלה.
    5. הכפל נבדק רק בסוף : כל מכפלה היא ספרה של המנה כפול המחלק.
    6. מקום ריק משמאל למספר קצר נחשב 0.

    שני התרגילים של השאלה, כפי שהם כתובים בעמוד :

    ```python title="the two puzzles"
    PART_A = """
    העיתים
    צוק
    וצה
    וגצע
    עגוע
    צקתע
    ההות
    וקית
    קוו
    """.split()

    PART_B = """
    אייזנקוט
    גדי
    דגדאט
    גדי
    זאקא
    קינו
    ייגי
    נגזי
    יוטג
    דגקא
    אדגי
    נגזי
    נקג
    """.split()
    ```

    #### למה זה נכון { .sol-proof }

    **הפתרון מתאים.** הכפל, שלא השתמשנו בו אחרי צעד 1, מסתדר :

    \[
    \begin{aligned}
    1 \cdot 897 &= 897 \\
    6 \cdot 897 &= 5382 \\
    9 \cdot 897 &= 8073 \\
    7 \cdot 897 &= 6279 \\
    16979 \cdot 897 + 723 &= 15230886
    \end{aligned}
    \]

    **הפתרון יחיד.** כל צעד פסל את שאר האפשרויות. גם הקוד, שעובר על כל ההצבות, מחזיר בכל אחד
    מהתרגילים הצבה אחת בלבד.

## נקודות חשובות ושאלות המשך

??? trap "מלכודת : לשכוח את ההלוואה"
    מי שכותב <bdo dir="ltr">ק − ד = ק</bdo> בעשרות של חיסור 1 בסעיף ב מסיק ש-ד היא 0. בלי לבדוק אם העמודה הלוותה
    1, או לוותה 10, מקבלים ספרה שגויה כבר בהתחלה.

??? trap "מלכודת : להתחיל מהספרה הראשונה"
    הספרה המובילה של המחולק נראית כמו התחלה טבעית, אבל בסעיף א היא נמצאת אחרונה. מתחילים מהעמודה
    שיש בה הכי פחות אפשרויות, בכל מקום שבו היא נמצאת.

??? trap "מלכודת : לעצור כשמצאנו פתרון"
    הצבה שמתאימה עדיין לא מוכיחה שאין אחרת. צריך להראות שכל אפשרות שנזנחה נפסלה, למשל <bdo dir="ltr">ו = 3</bdo> בצעד 4
    של סעיף א.

??? followup "שאלות המשך"
    - **כמה הצבות היה צריך לבדוק בחיפוש מלא, בלי לחשוב?**

        ??? fu-answer "תשובה"
            בוחרים ספרה לכל אחת מתשע האותיות : \( 10 \cdot 9 \cdots 2 = 3{,}628{,}800 \) הצבות. הקוד
            בודק הרבה פחות, כי הוא עוצר בעמודה הראשונה שלא מסתדרת.

    - **למה הכפל לא היה נחוץ בסעיף א?**

        ??? fu-answer "תשובה"
            החיסורים לבדם כבר נותנים ספרה אחת לכל אות. הכפל הוא מידע נוסף, ולכן הוא טוב כבדיקה : אילו
            טעינו בדרך, כמעט בטוח שהוא לא היה מסתדר.

    - **איך בודקים את התוצאה מהר, בלי לכפול?**

        ??? fu-answer "תשובה"
            בודקים שאריות בחלוקה ל-9, לפי סכום הספרות. בסעיף א 526 נותן 4, ‏762 נותן 6 ו-225 נותן 0.
            לכן צריך לצאת \( 4 \cdot 6 + 0 = 24 \), כלומר שארית 6. סכום הספרות של 401037 הוא 15, וגם
            הוא נותן 6. הבדיקה תופסת רוב טעויות, אבל לא החלפת סדר בין ספרות.

    - **איך בונים חידה כזאת עם מילים לבחירתכם?**

        ??? fu-answer "תשובה"
            עוברים על ההצבות של אותיות שתי המילים, מחשבים את החילוק, וזורקים תרגיל שבו מופיעה הספרה
            החסרה. מהשאר משאירים רק תרגיל שהקוד מחזיר עבורו הצבה אחת.
