"""第 19 講：用 requests 當 MCP 用戶端，列出、呼叫 Langflow 流程工具。

MCP 走的就是 HTTP：每一步都是 POST 一段 JSON 到同一個網址，拿回一段 JSON。
先在 Langflow：Projects → 課程專案 → MCP Server 分頁 → Edit Tools 勾選流程、點那一列填 Tool name；Auth 選 API Key。
.env 加兩行（見 .env.example 的 Langflow 段）：
    LANGFLOW_API_KEY=sk-...           Settings → Langflow API Keys 建立
    LANGFLOW_MCP_URL=https://...      MCP Server 分頁 JSON 裡結尾是 /streamable 的網址
在 repo 根目錄執行：
    python demo/langflow/mcp_client.py
選填：.env 的 LANGFLOW_MCP_TOOL 指定要呼叫哪個工具（沒填就用第一個）；
      問題可以接在後面：python demo/langflow/mcp_client.py "幫我拍一張"
"""
import json
import os
import sys

import requests
from dotenv import load_dotenv

load_dotenv(".env")                       # 讀 repo 根目錄的 .env
URL = os.environ.get("LANGFLOW_MCP_URL")
KEY = os.environ.get("LANGFLOW_API_KEY")
if not URL or not KEY:
    sys.exit("請在 .env 填 LANGFLOW_MCP_URL 和 LANGFLOW_API_KEY（見 .env.example 的 Langflow 段）")

HEADERS = {"x-api-key": KEY,                                   # 金鑰
           "Accept": "application/json, text/event-stream"}   # MCP 規定要寫


def send(method, params):
    body = {"jsonrpc": "2.0", "id": 1, "method": method, "params": params}
    r = requests.post(URL, json=body, headers=HEADERS, timeout=60)
    r.raise_for_status()                  # 沒帶金鑰會在這裡停：401
    r.encoding = "utf-8"                  # 回應沒寫編碼，中文要指定 utf-8
    # 回應長這樣：event: message ／ data: {...}，取出 data: 後面的 JSON
    for line in r.text.splitlines():
        if line.startswith("data:"):
            return json.loads(line[5:])


# ① 握手：告訴伺服器我是誰、用哪一版規則
send("initialize", {"protocolVersion": "2025-03-26",
                    "capabilities": {},
                    "clientInfo": {"name": "course", "version": "1"}})

# ② 問：你有哪些工具？
tools = send("tools/list", {})["result"]["tools"]
for t in tools:
    print("工具：", t["name"], "｜參數", list(t["inputSchema"]["properties"]))
    print("  說明：", t["description"])

# ③ 呼叫工具：給工具名稱和參數
name = os.environ.get("LANGFLOW_MCP_TOOL") or tools[0]["name"]
questions = sys.argv[1:] or ["退貨要幾天？", "我的訂單到哪了？", "嗨"]
for question in questions:
    reply = send("tools/call", {"name": name, "arguments": {"input_value": question}})
    text = reply["result"]["content"][0]["text"]
    print("呼叫", name, "（" + question + "）→", text)
