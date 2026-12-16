"""第 10 講：回頭看第 06 講。harness 就是「工具呼叫＋迴圈」。

五步：① 送工具清單 → ② 模型回請求單 → ③ 程式檢查 → ④ 執行
      → ⑤ 用 "tool" 角色把結果放回 messages，再問模型；直到它直接回答。
雲端用 .env 的 LLM_*，本機用 LOCAL_*；沒設定的那家會跳過。
在 repo 根目錄執行：
    python demo/validated-tool/tool_loop.py
"""
import json
import os

from dotenv import load_dotenv
from openai import OpenAI

from check_requests import run_request   # 上面那支的檢查＋執行（白名單）

load_dotenv(".env")
TOOLS = [{
    "type": "function",
    "function": {
        "name": "count_letter",
        "description": "數一段文字裡某一個字元出現幾次",
        "parameters": {
            "type": "object",
            "properties": {"text": {"type": "string"},
                           "letter": {"type": "string"}},
            "required": ["text", "letter"],
        },
    },
}]

services = [("雲端", "LLM_BASE_URL", "LLM_API_KEY", "LLM_MODEL"),
            ("本機", "LOCAL_BASE_URL", "LOCAL_API_KEY", "LOCAL_MODEL")]

if __name__ == "__main__":  # 被 import 時不跑（照抄就好）
    for name, url, key, model in services:
        if not os.environ.get(url) or not os.environ.get(model):
            print(f"== {name}：.env 沒有 {url}／{model}，跳過")
            continue
        client = OpenAI(base_url=os.environ[url],
                        api_key=os.environ.get(key) or "ollama")
        print(f"== {name}：{os.environ[model]}")
        messages = [{"role": "user",
                     "content": "strawberry 裡有幾個 r？請用工具數，再用一句話回答。"}]
        for step in range(1, 4):                       # 最多三圈，避免停不下來
            resp = client.chat.completions.create(model=os.environ[model],
                                                  messages=messages, tools=TOOLS,
                                                  max_completion_tokens=2048)
            msg = resp.choices[0].message
            if not msg.tool_calls:                     # 不再要工具：這就是最終回答
                print(f"  第 {step} 圈：模型直接回答 →", (msg.content or "").strip())
                break
            call = msg.tool_calls[0]
            print(f"  第 {step} 圈：模型要求 {call.function.name} {call.function.arguments}")
            result = run_request(call.function.name, call.function.arguments)
            print("          程式檢查、執行後：", result)
            messages.append(msg.model_dump(exclude_none=True))   # 模型那張請求單
            messages.append({"role": "tool",                     # 第四種角色：工具結果
                             "tool_call_id": call.id,
                             "content": json.dumps(result, ensure_ascii=False)})
        print("  這次送出的角色：", [m["role"] for m in messages])
