# Facebook Ads Analyzer (Arabic)

Read a Meta (Facebook) Ads Manager CSV export and get an Arabic report: total spend, results and cost per result, the campaigns that are wasting money, the best campaign, what to stop, what to increase, and three actions each with the number behind it and a success metric.

Local MCP server. Python 3 standard library only. No API, no login, no upload, no telemetry.

## The part that actually breaks

A Meta export is not a clean CSV:

- It starts with summary lines (account name, reporting window, export date), so the header is on line 3, 4 or later.
- The header can be Arabic or English depending on the account language.
- Numbers arrive as `1,234.50 EGP`, `١٬٢٠٠٫٥٠`, `—`, or `0.00`.

The parser handles all three: it scans the first 25 lines for the first row that matches at least three known columns (and must include a campaign column plus spend or results), maps Arabic and English aliases, and reads Arabic-Indic digits, separators, currency suffixes and dashes. A row whose unquoted commas shift its columns is skipped and counted, not silently misread.

## What the report contains

- Total spend, total results, overall cost per result, and the median cost per result across campaigns.
- **Waste ranking**: campaigns that spent money with zero results, or whose cost per result is more than twice the median, ordered by how much money is at stake.
- **Best campaign**: lowest cost per result among campaigns with results.
- **Three actions**, each with the number behind it and a success metric. For example: stop the top wasting campaign, and the metric is its monthly spend dropping below half or its cost per result falling under the median.
- A `limits_ar` / `limits_en` note: this is arithmetic on the file's own numbers, it does not explain why a campaign performed as it did, and it does not compare periods.

## Test

```bash
python3 tests/test_client.py
```

Two synthetic exports that mimic the real format, one English and one Arabic:

| File | Shape | Result |
|---|---|---|
| `tests/samples/meta_export_en.csv` | Header on line 4 after account and reporting lines; quoted numbers with thousands separators; one campaign burning 2,600 with zero results, two more with zero results, one paused | spend 12,250.50, 80 results, cost per result 153.13 against a median of 90.80, best campaign `Lookalike 2% buyers` at 81.59, 40.4% of spend flagged |
| `tests/samples/meta_export_ar.csv` | Header on line 3; Arabic column names; Arabic-Indic digits and separators; one broad-audience campaign with zero results | spend 2,450.50, 75 results, cost per result 32.67, best campaign the retargeting one at 24.29 |

## Install

```json
{"mcpServers": {"ads": {"type": "stdio", "command": "python3", "args": ["<repo>/server/ads_mcp.py"]}}}
```

## Limits

- Campaign-level analysis only; it does not break down ads or ad sets unless you export at that level.
- No industry benchmarks, no predictions, no explanation of why a campaign performed as it did.
- Needs a Campaigns report that includes spend and results columns.

## Licence

MIT. Needs `python3`.
