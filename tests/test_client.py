#!/usr/bin/env python3
"""Speak MCP to the server and analyse the two synthetic Meta exports."""
import json, os, subprocess, sys
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SERVER = os.path.join(ROOT, "server", "ads_mcp.py")
samples = [os.path.join(ROOT, "tests", "samples", "meta_export_en.csv"),
           os.path.join(ROOT, "tests", "samples", "meta_export_ar.csv")]
proc = subprocess.Popen([sys.executable, SERVER], stdin=subprocess.PIPE, stdout=subprocess.PIPE, text=True)
payloads = [{"jsonrpc": "2.0", "id": 1, "method": "initialize", "params": {}},
            {"jsonrpc": "2.0", "id": 2, "method": "tools/list", "params": {}}]
for i, s in enumerate(samples, 10):
    payloads.append({"jsonrpc": "2.0", "id": i, "method": "tools/call",
                     "params": {"name": "analyze_ads", "arguments": {"file_path": s}}})
for p in payloads:
    proc.stdin.write(json.dumps(p) + "\n")
proc.stdin.close()
out = [json.loads(l) for l in proc.stdout if l.strip()]
proc.wait()
print("server:", out[0]["result"]["serverInfo"])
print("tools:", [t["name"] for t in out[1]["result"]["tools"]])
for resp in out[2:]:
    d = json.loads(resp["result"]["content"][0]["text"])
    if not d.get("ok"):
        print("FAILED:", d); continue
    print("\n=====", os.path.basename(d["source"]), "| header on line", d["header_line"])
    print("columns found:", list(d["columns_found"]))
    print("spend:", d["total_spend"], "| results:", d["total_results"], "| cpr:", d["cost_per_result"],
          "| median:", d["median_cost_per_result"])
    print("best:", d["best_campaign"])
    print("waste:", [(w["campaign"], w["spend"], w["results"]) for w in d["waste"]])
    print("wasted share:", d["wasted_share"])
    print("report:\n" + d["report_ar"])
