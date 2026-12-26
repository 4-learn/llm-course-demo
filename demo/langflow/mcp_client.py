"""第 19 講：把 Langflow 流程當成 MCP 工具，用 Python 的 MCP 用戶端列出、呼叫。

先在 Langflow：Projects → 課程專案 → MCP Server 分頁 → Edit Tools 勾選流程、點那一列填 Tool name；Auth 選 API Key。
.env 加兩行（見 .env.example 的 Langflow 段）：
    LANGFLOW_API_KEY=sk-...           Settings → Langflow API Keys 建立
    LANGFLOW_MCP_URL=https://...      MCP Server 分頁 JSON 裡結尾是 /streamable 的網址
在 repo 根目錄執行：
    python demo/langflow/mcp_client.py
"""
import asyncio
import os
import sys

import httpx2
from dotenv import load_dotenv
from mcp import ClientSession
from mcp.client.streamable_http import streamable_http_client


async def main(url, key):
    async with httpx2.AsyncClient(headers={"x-api-key": key}, timeout=120) as http:
        async with streamable_http_client(url, http_client=http) as streams:
            async with ClientSession(streams[0], streams[1]) as session:
                await session.initialize()                     # 握手：雙方說好規則
                tools = (await session.list_tools()).tools     # ① 問：你有哪些工具？
                for t in tools:
                    print("工具：", t.name, "｜參數", list(t.input_schema.get("properties", {})))
                    print("  說明：", t.description)
                name = tools[0].name
                for question in ["退貨要幾天？", "我的訂單到哪了？", "嗨"]:   # ② 呼叫工具
                    result = await session.call_tool(name, {"input_value": question})
                    text = " ".join(c.text for c in result.content if hasattr(c, "text"))
                    print(f"呼叫 {name}（{question}）→ {text}")


if __name__ == "__main__":
    load_dotenv(".env")                       # 讀 repo 根目錄的 .env
    url = os.environ.get("LANGFLOW_MCP_URL")
    key = os.environ.get("LANGFLOW_API_KEY")
    if not url or not key:
        sys.exit("請在 .env 填 LANGFLOW_MCP_URL 和 LANGFLOW_API_KEY（見 .env.example 的 Langflow 段）")
    asyncio.run(main(url, key))
