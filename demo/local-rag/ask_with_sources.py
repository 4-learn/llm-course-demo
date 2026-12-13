"""RAG 最後一步：把找到的片段交給模型寫回答，再由程式檢查引用的來源。

需要 .env（免費線、付費線皆可）。只送合成文字。
在 repo 根目錄執行：
    python demo/local-rag/ask_with_sources.py
"""
import os
import re

from dotenv import load_dotenv
from openai import OpenAI

from answer_with_source import docs, pick_keyword  # 沿用上一支的資料與規則

load_dotenv()
client = OpenAI(
    api_key=os.environ["LLM_API_KEY"],
    base_url=os.environ["LLM_BASE_URL"],
)

for question in ["哪天上課？", "作業何時繳交？", "可以退費嗎？"]:
    word = pick_keyword(question)
    hits = [d for d in docs if word and word in d["text"]]
    print("問：", question)
    if not hits:  # 沒證據就不呼叫模型，省錢也不會亂編
        print("  資料不足，請查證。（沒有呼叫模型）")
        continue
    context = "\n".join(f"[{d['source']}] {d['text']}" for d in hits)
    prompt = (f"只根據下面的資料，用一句繁體中文回答問題，"
              f"最後寫「來源：」加上方括號裡的代號。\n{context}\n問題：{question}")
    response = client.chat.completions.create(
        model=os.environ["LLM_MODEL"],
        messages=[{"role": "user", "content": prompt}],
        max_completion_tokens=2048,
    )
    reply = response.choices[0].message.content or ""
    cited = re.findall(r"來源[:：]\s*\[?([A-Z])", reply)  # 抓出它寫的代號
    allowed = {d["source"] for d in hits}                   # 真的有給它的代號
    ok = bool(cited) and set(cited) <= allowed
    print("  模型：", reply.strip().replace("\n", " "))
    print("  引用檢查：", "✓ 來源有給過" if ok else "✗ 來源不對或沒寫")
