"""第 05 講：同一份 messages，送給兩家服務，回應長得一樣。

角色只有三種：system（規則）、user（使用者）、assistant（模型說過的話）。
第一家用 .env 的 LLM_*，第二家用 LLM2_*（例如 NVIDIA 和 Gemini）；沒設定的那家會跳過。
在 repo 根目錄執行：
    python demo/chat-roles/same_messages.py
"""
import os

from dotenv import load_dotenv
from openai import OpenAI

load_dotenv(".env")

messages = [
    {"role": "system", "content": "你是客服，只用繁體中文、一句話回答。"},
    {"role": "user", "content": "我喜歡烏龍茶。"},
    {"role": "assistant", "content": "好的，記住了。"},          # 模型「說過」的話，由我們補上
    {"role": "user", "content": "我剛剛說我喜歡什麼茶？"},
]

services = [
    ("第一家", "LLM_BASE_URL", "LLM_API_KEY", "LLM_MODEL"),
    ("第二家", "LLM2_BASE_URL", "LLM2_API_KEY", "LLM2_MODEL"),
]

for name, url, key, model in services:
    if not os.environ.get(url) or not os.environ.get(model):
        print(f"== {name}：.env 沒有 {url}／{model}，跳過")
        continue
    client = OpenAI(base_url=os.environ[url], api_key=os.environ[key])
    resp = client.chat.completions.create(model=os.environ[model],
                                          messages=messages,
                                          max_completion_tokens=2048)
    choice = resp.choices[0]
    print(f"== {name}：{resp.model}")
    print("  回答（choices[0].message.content）：", choice.message.content.strip())
    print("  角色（choices[0].message.role）：", choice.message.role)
    print("  停止原因（finish_reason）：", choice.finish_reason)
    print("  token（usage）：提問", resp.usage.prompt_tokens,
          "／回答", resp.usage.completion_tokens)
