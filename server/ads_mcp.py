#!/usr/bin/env python3
"""MCP server (JSON-RPC 2.0 over stdio) for facebook-ads-analyzer.

Tools:
  analyze_ads        - read a Meta Ads Manager CSV export and return an Arabic report.
  supported_columns  - list the English and Arabic column names the parser recognises.

Local only: no API, no login, no telemetry, standard library only.
"""
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from analyzer import analyze  # noqa: E402
from columns import ALIASES  # noqa: E402

SERVER_INFO = {"name": "facebook-ads-analyzer", "version": "1.0.0"}

TOOLS = [
    {"name": "analyze_ads",
     "description": ("Read a Meta Ads Manager CSV export and return an Arabic report: total spend, results and "
                     "cost per result, campaigns ranked by waste (spend with no results, or a cost per result above "
                     "twice the median), the best campaign, what to stop and what to increase, and three actions "
                     "each with the number behind it and a success metric. It finds the real header itself, below "
                     "Meta's summary lines, in English or Arabic, and reads Arabic-Indic digits and currency "
                     "suffixes. Everything is local: no API, no login, no upload."),
     "inputSchema": {"type": "object", "properties": {
         "file_path": {"type": "string", "description": "Path to the exported CSV."},
         "csv_text": {"type": "string", "description": "The CSV content, if you have it as text."}},
         "required": []}},
    {"name": "supported_columns",
     "description": "List the English and Arabic column names the parser recognises, so you can tell a user which export columns matter.",
     "inputSchema": {"type": "object", "properties": {}}},
]


def _text(payload):
    return [{"type": "text", "text": json.dumps(payload, ensure_ascii=False, indent=2)}]


def call(name, args):
    if name == "analyze_ads":
        if args.get("csv_text"):
            return _text(analyze(text=args["csv_text"]))
        path = args.get("file_path")
        if not path:
            return _text({"ok": False, "error": "NO_INPUT",
                          "message_ar": "ابعت مسار ملف CSV أو نص الملف.",
                          "message_en": "Pass file_path or csv_text."})
        try:
            return _text(analyze(path=path))
        except FileNotFoundError:
            return _text({"ok": False, "error": "FILE_NOT_FOUND", "path": path,
                          "message_ar": "الملف مش موجود.", "message_en": "The file was not found."})
        except ValueError as e:
            msg = str(e)
            if msg == "HEADER_NOT_FOUND":
                return _text({"ok": False, "error": "HEADER_NOT_FOUND",
                              "message_ar": "مالقيتش صف الهيدر. لازم يكون فيه على الأقل اسم الحملة والمبلغ المنفق أو النتائج.",
                              "message_en": "No header row found: need at least campaign name plus spend or results."})
            return _text({"ok": False, "error": msg})
    if name == "supported_columns":
        return _text({"ok": True, "columns": ALIASES})
    raise KeyError(name)


def handle(req):
    method, rid = req.get("method"), req.get("id")
    if method == "initialize":
        return {"jsonrpc": "2.0", "id": rid, "result": {"protocolVersion": "2024-11-05",
                "capabilities": {"tools": {}}, "serverInfo": SERVER_INFO}}
    if method in ("notifications/initialized", "initialized"):
        return None
    if method == "tools/list":
        return {"jsonrpc": "2.0", "id": rid, "result": {"tools": TOOLS}}
    if method == "tools/call":
        p = req.get("params") or {}
        try:
            content = call(p.get("name"), p.get("arguments") or {})
        except KeyError:
            return {"jsonrpc": "2.0", "id": rid, "error": {"code": -32602, "message": f"Unknown tool: {p.get('name')}"}}
        return {"jsonrpc": "2.0", "id": rid, "result": {"content": content, "isError": False}}
    if method == "ping":
        return {"jsonrpc": "2.0", "id": rid, "result": {}}
    return {"jsonrpc": "2.0", "id": rid, "error": {"code": -32601, "message": f"Method not found: {method}"}}


def main():
    for line in sys.stdin:
        line = line.strip()
        if not line:
            continue
        try:
            req = json.loads(line)
        except json.JSONDecodeError:
            sys.stdout.write(json.dumps({"jsonrpc": "2.0", "id": None, "error": {"code": -32700, "message": "Parse error"}}) + "\n")
            sys.stdout.flush()
            continue
        resp = handle(req)
        if resp is not None:
            sys.stdout.write(json.dumps(resp, ensure_ascii=False) + "\n")
            sys.stdout.flush()


if __name__ == "__main__":
    main()
