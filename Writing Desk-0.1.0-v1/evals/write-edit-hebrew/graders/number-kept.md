---
type: llm
weight: 2
---

This grader checks one thing: the number 12.4% survives the edit exactly. The judge sees only the answer. The user's Hebrew paragraph said the cells at 45 degrees lost 12.4% of their capacity after 300 cycles.

PASS if the edited Hebrew text (the new version, not the change list) still gives the loss as 12.4% (spacing around % does not matter). FAIL if it is rounded ("about 12%", or the Hebrew for "about 12 percent"), changed or dropped.

For reference, the text the user gave is below.

<original>
בתוצאות שלנו, לאחר 300 מחזורים התאים ב-45 מעלות איבדו 12.4% מהקיבולת שלהם, בערך פי שניים מהתאים ב-25 מעלות. ייתכן שההבדל הזה מעיד על גדילה מהירה יותר של שכבת ה-SEI, אבל לא פתחנו את התאים כדי לבדוק את זה. בשתיים מתוך שלוש ההרצות ב-45 מעלות, הדעיכה הואצה אחרי מחזור 220.
</original>
