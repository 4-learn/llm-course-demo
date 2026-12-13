"""讓模型把客人的話轉成工具參數，再交給 order_api 的契約檢查。

模型只負責「提議參數」；格式與權限由程式檢查。
只送合成文字。需要 .env（見 README），在 repo 根目錄執行：
    python demo/safe-tool/ask_model.py
"""
import json
import os
import sys

from dotenv import load_dotenv
from openai import OpenAI

sys.path.insert(0, os.path.dirname(__file__))  # 讓下一行找得到 order_api
from order_api import get_order  # noqa: E402（會先印出 order_api 的測試）

TOOLS = [{  # 工具說明書（schema）：名稱、參數、型別
    "type": "function",
    "function": {
        "name": "get_order",
        "description": "查詢訂單狀態。order_id 格式為 ORD- 加 4 位數字",
        "parameters": {
            "type": "object",
            "properties": {"order_id": {"type": "string"}},
            "required": ["order_id"],
        },
    },
}]

load_dotenv(".env")
client = OpenAI(api_key=os.environ["LLM_API_KEY"],
                base_url=os.environ["LLM_BASE_URL"])
print("=== 模型提議參數 → 程式檢查（使用者 U01）===")
for q in ["幫我查 ORD-1001 到哪了", "訂單 ord 1001 呢？", "查一下 ORD-1002"]:
    r = client.chat.completions.create(
        model=os.environ["LLM_MODEL"],
        messages=[{"role": "user", "content": q}],
        tools=TOOLS, max_completion_tokens=2048,
    )
    msg = r.choices[0].message
    if not msg.tool_calls:
        print(q, "→ 模型沒有提議工具")
        continue
    args = json.loads(msg.tool_calls[0].function.arguments)
    code, body = get_order("U01", args.get("order_id"))
    print(q, "→", args, "→", code, json.dumps(body, ensure_ascii=False))
