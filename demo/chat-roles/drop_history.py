"""第 05 講（先猜）：拿掉前面的對話、換掉 system，回答會怎麼變？

模型不會記得上一次呼叫：每次都只看「這一次送出去的 messages」。
雲端用 .env 的 LLM_*，本機用 LOCAL_*；沒設定的那家會跳過。
在 repo 根目錄執行：
    python demo/chat-roles/drop_history.py
"""
import os

from dotenv import load_dotenv
from openai import OpenAI

load_dotenv(".env")

question = {"role": "user", "content": "我剛剛說我喜歡什麼茶？"}
history = [{"role": "user", "content": "我喜歡烏龍茶。"},
           {"role": "assistant", "content": "好的，記住了。"}]
zh = {"role": "system", "content": "只用繁體中文、一句話回答。"}
en = {"role": "system", "content": "Answer in English, one sentence."}

tests = [("A 帶著前面的對話", [zh] + history + [question]),
         ("B 只送最後一句", [zh, question]),
         ("C system 改成只回英文", [en] + history + [question])]

services = [("雲端", "LLM_BASE_URL", "LLM_API_KEY", "LLM_MODEL"),
            ("本機", "LOCAL_BASE_URL", "LOCAL_API_KEY", "LOCAL_MODEL")]

for name, url, key, model in services:
    if not os.environ.get(url) or not os.environ.get(model):
        print(f"== {name}：.env 沒有 {url}／{model}，跳過")
        continue
    client = OpenAI(base_url=os.environ[url],
                    api_key=os.environ.get(key) or "ollama")
    print(f"== {name}：{os.environ[model]}")
    for label, messages in tests:
        resp = client.chat.completions.create(model=os.environ[model],
                                              messages=messages,
                                              max_completion_tokens=2048)
        print(f"  {label}（送出 {len(messages)} 則）→",
              resp.choices[0].message.content.strip())
