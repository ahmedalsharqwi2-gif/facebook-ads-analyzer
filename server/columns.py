"""Column aliases for Meta Ads Manager exports, in English and Arabic.

A Meta export is not a clean CSV: it starts with a few summary lines (account
name, reporting window, export date), and the real header can be on line 3, 4 or
later. The header itself can be English or Arabic depending on the account
language. This module holds the aliases used to find the header and to map
columns, so nothing is guessed per file.
"""

ALIASES = {
    "campaign": ["campaign name", "campaign", "اسم الحملة", "الحملة", "اسم حمله"],
    "adset": ["ad set name", "adset name", "ad set", "اسم المجموعة الإعلانية", "المجموعة الإعلانية"],
    "ad": ["ad name", "اسم الإعلان", "الإعلان"],
    "spend": ["amount spent", "spend", "amount spent (egp)", "amount spent (usd)", "المبلغ المنفق",
              "المبلغ الذي تم إنفاقه", "الإنفاق", "قيمة الإنفاق"],
    "results": ["results", "النتائج", "عدد النتائج"],
    "cost_per_result": ["cost per result", "تكلفة النتيجة", "تكلفة كل نتيجة"],
    "impressions": ["impressions", "مرات الظهور", "الظهور"],
    "reach": ["reach", "الوصول"],
    "clicks": ["clicks", "link clicks", "النقرات", "نقرات الرابط"],
    "ctr": ["ctr", "ctr (all)", "نسبة النقر إلى الظهور", "نسبة النقر"],
    "objective": ["objective", "الهدف", "هدف الحملة"],
    "delivery": ["delivery", "الحالة", "حالة التسليم"],
    "budget": ["budget", "الميزانية"],
    "frequency": ["frequency", "التكرار"],
}

# a header row must contain at least this many distinct known columns
MIN_HEADER_HITS = 3
