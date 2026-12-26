"""第 17 講：同樣幾句話，「關鍵字規則」和「模型分類」各走到哪個出口。

規則（第 16 講）只認字：「退款」不是「退貨」，就認不得。
模型看意思：「商品不想要了」也知道是退貨，但每次結果可能不同。
所以模型回的字，程式只接受兩個合法出口，其他一律人工確認。
這就是 Langflow 的 Smart Router 在做的事。需要 .env，在 repo 根目錄執行：
    python demo/model-routing/route_compare.py
"""

import os

from dotenv import load_dotenv
from openai import OpenAI

# 第 16 講的規則表
RULES = [("退貨", "退貨說明"), ("訂單", "訂單查詢")]
# 模型只能從這兩個挑
EXITS = ["退貨說明", "訂單查詢"]
FALLBACK = "人工確認"
QUESTIONS = ["我要退款", "商品不想要了", "東西寄到哪了？",
             "我的訂單到哪了？", "你們週末有開嗎？", "嗨"]


def by_rule(question):
    for keyword, exit_name in RULES:
        if keyword in question:
            return exit_name
    return FALLBACK


def by_model(client, question):
    prompt = ("把客服問題分到其中一類：退貨說明、訂單查詢。"
              "都不像就回「無」。"
              "只回類別名稱，不要解釋。\n"
              "問題：" + question)
    # nemotron 會先想再答，tokens 給夠才不會空白
    reply = client.chat.completions.create(
        model=os.environ["LLM_MODEL"],
        messages=[{"role": "user", "content": prompt}],
        max_completion_tokens=2048)
    answer = (reply.choices[0].message.content or "").strip()
    # 只接受合法出口；「無」、亂回、空白都交給人
    if answer in EXITS:
        return answer
    return FALLBACK


load_dotenv(".env")
client = OpenAI(api_key=os.environ["LLM_API_KEY"],
                base_url=os.environ["LLM_BASE_URL"])
for q in QUESTIONS:
    print(q, "｜規則：" + by_rule(q), "｜模型：" + by_model(client, q))
