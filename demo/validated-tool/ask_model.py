"""工具呼叫：讓模型「提議」工具，程式檢查後才執行。

需要 .env（免費線、付費線皆可）。只送合成文字。
在 repo 根目錄執行：
    python demo/validated-tool/ask_model.py
"""
import os

from dotenv import load_dotenv
from openai import OpenAI

from check_requests import run_request  # 上一支程式的檢查函式

load_dotenv()
client = OpenAI(
    api_key=os.environ["LLM_API_KEY"],
    base_url=os.environ["LLM_BASE_URL"],
)

# 告訴模型有哪些工具可用（格式依各家文件，可能會變）
TOOLS = [{
    "type": "function",
    "function": {
        "name": "count_letter",
        "description": "數一段文字裡某一個字元出現幾次",
        "parameters": {
            "type": "object",
            "properties": {
                "text": {"type": "string"},
                "letter": {"type": "string"},
            },
            "required": ["text", "letter"],
        },
    },
}]

questions = ["banana 裡有幾個 a？", "banana 裡 an 出現幾次？"]
for q in questions:
    response = client.chat.completions.create(
        model=os.environ["LLM_MODEL"],
        messages=[{"role": "user", "content": q + "請用工具。"}],
        tools=TOOLS,
        max_completion_tokens=2048,
    )
    message = response.choices[0].message
    print("問：", q)
    if not message.tool_calls:  # 模型沒提議工具，只回文字
        print("  模型沒有提議工具：", message.content)
        continue
    call = message.tool_calls[0].function
    print("  模型提議：", call.name, call.arguments)
    print("  程式檢查後：", run_request(call.name, call.arguments))
