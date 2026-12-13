"""同一個問題，給模型「整頁 HTML」和「抽出的文字」，比 token 用量與回答。

沒有正文的頁面不送模型，直接回報「抽取不足」。
需要 .env（免費線、付費線皆可）。只送合成文字。
在 repo 根目錄執行：
    python demo/html-text-extract/ask_model.py
"""
import os

from dotenv import load_dotenv
from openai import OpenAI

from extract_report import extract
from pages import PAGES

load_dotenv()
client = OpenAI(api_key=os.environ["LLM_API_KEY"],
                base_url=os.environ["LLM_BASE_URL"])
QUESTION = ("活動是星期幾、幾點、在哪裡？"
            "只根據資料，一句話回答。")


def ask(material):                  # 送資料＋問題
    resp = client.chat.completions.create(
        model=os.environ["LLM_MODEL"],
        messages=[{"role": "user", "content":
                   "資料：\n" + material + "\n\n" + QUESTION}],
        max_completion_tokens=2048)
    answer = resp.choices[0].message.content
    return resp.usage.prompt_tokens, answer  # 提問用幾個 token


for url, html in PAGES:
    r = extract(url, html)
    print("來源：", url, "狀態：", r["status"])
    if r["status"] != "ok":         # 沒正文：不送模型
        print("  不送模型，回報抽取不足")
        continue
    for name, material in [("整頁 HTML", html),
            ("抽出文字", "\n".join(r["lines"]))]:
        tokens, answer = ask(material)  # 同題各問一次
        print(f"  {name}：提問 {tokens} tokens")
        print("    回答：", (answer or "（沒有可見回答）").strip())
