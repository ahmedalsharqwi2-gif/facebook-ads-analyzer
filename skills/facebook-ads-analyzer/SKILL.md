---
name: facebook-ads-analyzer
description: Read a Meta (Facebook) Ads Manager CSV export and produce an Arabic report with spend, results, cost per result, the campaigns wasting money, the best campaign and three concrete actions. Use when someone uploads or points at an Ads Manager export and asks تحليل الإعلانات, فين بضيع الفلوس, or which campaign to stop.
---

# Facebook Ads Analyzer

One tool on the `ads` MCP server: `analyze_ads` (pass `file_path` or `csv_text`). `supported_columns` lists the recognised column names.

## The export is messy on purpose

A real Meta export starts with two or three summary lines before the header, and the header can be Arabic or English. The parser finds the header itself: the first line that matches at least three known columns, including a campaign column plus spend or results. It then reads Arabic-Indic digits, thousands separators, currency suffixes and dashes for "not available".

If it returns `HEADER_NOT_FOUND`, the file is not an Ads Manager export (or the wrong report type); ask for the Campaigns report with the spend and results columns.

## What to tell the person

Lead with the numbers, in their language: total spend, total results, cost per result against the median, then the worst campaign and the best one, then the three actions.

- Say the ranking rule plainly: a campaign is flagged when it spent money with zero results, or when its cost per result is more than twice the median.
- Every action carries a number from the file and a success metric. Keep them attached.
- Say what this is not: arithmetic on the file's own numbers. It does not explain why a campaign performed that way, and it does not compare against another period unless the person exports one.

## Never invent

No benchmark, no "typical cost per result for your industry", no predicted results from a budget increase. If the file has no results column at all, say the file cannot answer the results question and ask for an export that includes it.
