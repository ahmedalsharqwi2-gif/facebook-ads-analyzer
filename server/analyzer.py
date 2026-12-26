"""Turn a Meta Ads Manager export into an Arabic report.

The analysis is arithmetic on the file: spend, results, cost per result, ranking
by waste, best campaign, and three actions each tied to a number in the file and
a success metric. Nothing here knows why a campaign performed that way, and the
report says so.
"""
from parser import read_export, num


def _fmt(x, unit=""):
    if x is None:
        return "غير متاح"
    if abs(x - round(x)) < 0.005:
        return f"{int(round(x)):,}{unit}"
    return f"{x:,.2f}{unit}"


def analyze(path=None, text=None):
    data = read_export(text, is_text=True) if text else read_export(path)
    rows = []
    for r in data["rows"]:
        name = (r.get("campaign") or "").strip()
        if not name:
            continue
        spend = num(r.get("spend")) or 0.0
        results = num(r.get("results"))
        cpr = num(r.get("cost_per_result"))
        if cpr is None and results and results > 0:
            cpr = spend / results
        rows.append({
            "campaign": name,
            "spend": spend,
            "results": results or 0.0,
            "cost_per_result": cpr,
            "impressions": num(r.get("impressions")) or 0.0,
            "clicks": num(r.get("clicks")) or 0.0,
            "objective": (r.get("objective") or "").strip(),
            "delivery": (r.get("delivery") or "").strip(),
        })
    if not rows:
        return {"ok": False, "error": "NO_ROWS",
                "message_ar": "الملف اتقرأ لكن مفيش صفوف حملات فيه.",
                "message_en": "The file was read but it contains no campaign rows."}

    total_spend = sum(r["spend"] for r in rows)
    total_results = sum(r["results"] for r in rows)
    overall_cpr = (total_spend / total_results) if total_results else None

    with_results = [r for r in rows if r["results"] > 0 and r["cost_per_result"]]
    median_cpr = None
    if with_results:
        cprs = sorted(r["cost_per_result"] for r in with_results)
        mid = len(cprs) // 2
        median_cpr = cprs[mid] if len(cprs) % 2 else (cprs[mid - 1] + cprs[mid]) / 2

    waste = []
    for r in rows:
        if r["spend"] <= 0:
            continue
        if r["results"] == 0:
            waste.append({**r, "waste_reason": "صرف بدون أي نتيجة", "waste_score": r["spend"]})
        elif median_cpr and r["cost_per_result"] and r["cost_per_result"] > 2 * median_cpr:
            waste.append({**r, "waste_reason": "تكلفة النتيجة أكتر من ضعف الوسيط",
                          "waste_score": r["spend"] * (r["cost_per_result"] / median_cpr - 1)})
    waste.sort(key=lambda x: -x["waste_score"])
    wasted_spend = sum(r["spend"] for r in waste)

    best = min(with_results, key=lambda r: r["cost_per_result"]) if with_results else None

    actions = []
    if waste:
        top = waste[0]
        actions.append({
            "action_ar": f"أوقف «{top['campaign']}» أو أعد بناء استهدافها",
            "number": f"صرفت {_fmt(top['spend'])} وجابت {_fmt(top['results'])} نتيجة",
            "success_metric_ar": f"إنفاق الشهر على الحملة ينزل تحت {_fmt(top['spend'] * 0.5)} أو تكلفة النتيجة تنزل تحت {_fmt(median_cpr or 0)}",
        })
    if best:
        target = (best["spend"] * 1.3) if best["spend"] else None
        actions.append({
            "action_ar": f"زوّد ميزانية «{best['campaign']}» تدريجيًا",
            "number": f"تكلفة النتيجة عندها {_fmt(best['cost_per_result'])} مقابل وسيط {_fmt(median_cpr)}",
            "success_metric_ar": f"إنفاق {_fmt(target)} الشهر الجاي مع بقاء تكلفة النتيجة تحت {_fmt(best['cost_per_result'] * 1.15)}",
        })
    zero_result_count = sum(1 for r in rows if r["spend"] > 0 and r["results"] == 0)
    if zero_result_count:
        actions.append({
            "action_ar": "راجع إعداد التحويل (Pixel أو حدث النتيجة) للحملات اللي صرفت من غير نتائج",
            "number": f"{zero_result_count} " + ("حملة صرفت" if zero_result_count == 1 else "حملات صرفت") + f" من غير أي نتيجة، بإجمالي {_fmt(wasted_spend)}",
            "success_metric_ar": "كل حملة عليها إنفاق يكون عندها حدث نتيجة مسجّل، وإلا تتوقف",
        })
    elif overall_cpr:
        actions.append({
            "action_ar": "اختبر نسختين من أفضل إعلان في أفضل حملة",
            "number": f"إجمالي الإنفاق {_fmt(total_spend)} وتكلفة النتيجة {_fmt(overall_cpr)}",
            "success_metric_ar": f"نسخة تنزل بتكلفة النتيجة تحت {_fmt(overall_cpr * 0.9)} في أسبوعين",
        })
    actions = actions[:3]

    return {
        "ok": True,
        "source": data["source"],
        "header_line": data["header_line"],
        "preamble_skipped": data["preamble"],
        "columns_found": data["columns"],
        "campaign_count": len(rows),
        "skipped_rows": data.get("skipped_rows", 0),
        "total_spend": round(total_spend, 2),
        "total_results": round(total_results, 2),
        "cost_per_result": round(overall_cpr, 2) if overall_cpr else None,
        "median_cost_per_result": round(median_cpr, 2) if median_cpr else None,
        "best_campaign": best and {k: best[k] for k in ("campaign", "spend", "results", "cost_per_result")},
        "waste": [{k: r[k] for k in ("campaign", "spend", "results", "cost_per_result", "waste_reason")} for r in waste],
        "wasted_spend": round(wasted_spend, 2),
        "wasted_share": round(wasted_spend / total_spend, 3) if total_spend else None,
        "actions": actions,
        "report_ar": _report_ar(total_spend, total_results, overall_cpr, median_cpr, waste, best, actions, len(rows)),
        "limits_ar": ("ده حساب على أرقام الملف نفسه. مفيش هنا سبب نفسي ولا إبداعي لنتيجة أي حملة، "
                      "ومفيش مقارنة بفترة تانية لأن الملف بيغطي الفترة اللي اتصدّر فيها بس."),
        "limits_en": ("This is arithmetic on the file's own numbers. It does not explain why a campaign "
                      "performed as it did, and it does not compare against another period."),
    }


def _report_ar(total_spend, total_results, overall_cpr, median_cpr, waste, best, actions, n):
    lines = [
        f"إجمالي الإنفاق: {_fmt(total_spend)}",
        f"إجمالي النتائج: {_fmt(total_results)}",
        f"تكلفة النتيجة: {_fmt(overall_cpr)}" + (f" — ووسيط الحملات {_fmt(median_cpr)}" if median_cpr else ""),
        f"عدد الحملات في الملف: {n}",
    ]
    if best:
        lines.append(f"أفضل حملة: {best['campaign']} — {_fmt(best['cost_per_result'])} للنتيجة على إنفاق {_fmt(best['spend'])}")
    if waste:
        lines.append(f"أكبر إهدار: {waste[0]['campaign']} — {_fmt(waste[0]['spend'])} مقابل {_fmt(waste[0]['results'])} نتيجة")
        lines.append(f"إجمالي الإنفاق على الحملات اللي عليها ملاحظة: {_fmt(sum(w['spend'] for w in waste))}")
    for i, a in enumerate(actions, 1):
        lines.append(f"{i}) {a['action_ar']} — {a['number']} — مقياس النجاح: {a['success_metric_ar']}")
    return "\n".join(lines)
