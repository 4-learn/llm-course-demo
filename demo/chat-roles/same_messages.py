"""第 05 講：同一份 messages，送給兩家服務，回應長得一樣。

角色只有三種：system（規則）、user（使用者）、assistant（模型說過的話）。
雲端用 .env 的 LLM_*（NVIDIA Build），本機用 LOCAL_*（Ollama）；沒設定的那家會跳過。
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
    ("雲端", "LLM_BASE_URL", "LLM_API_KEY", "LLM_MODEL"),
    ("本機", "LOCAL_BASE_URL", "LOCAL_API_KEY", "LOCAL_MODEL"),
]

for name, url, key, model in services:
    if not os.environ.get(url) or not os.environ.get(model):
        print(f"== {name}：.env 沒有 {url}／{model}，跳過")
        continue
    client = OpenAI(base_url=os.environ[url],
                    api_key=os.environ.get(key) or "ollama")   # 本機不檢查金鑰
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
