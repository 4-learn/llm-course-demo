"""同樣幾句話，比較「關鍵字規則」和「模型分類」走到哪個出口。

圖形化工具的模型分類節點（如 Langflow 的 Smart Router）是請模型分類；這裡用 Python 做同一件事。
模型的回覆不一定照規矩，所以程式只接受三個合法出口，其他一律人工確認。
需要 .env（見 README），在 repo 根目錄執行：
    python demo/workflow-graph/llm_classify.py
"""

import os

from dotenv import load_dotenv
from openai import OpenAI

EXITS = ["退貨說明", "訂單查詢", "人工確認"]
RULES = [("退貨", "退貨說明"), ("訂單", "訂單查詢")]


def by_rule(question):
    for keyword, exit_name in RULES:
        if keyword in question:
            return exit_name
    return "人工確認"


def by_model(client, question):
    prompt = (f"把客服問題分到其中一類：{'、'.join(EXITS)}。"
              f"只回類別名稱，不要解釋。\n問題：{question}")
    r = client.chat.completions.create(
        model=os.environ["LLM_MODEL"],
        messages=[{"role": "user", "content": prompt}],
        max_completion_tokens=2048,
    )
    answer = (r.choices[0].message.content or "").strip()
    return answer if answer in EXITS else f"人工確認（模型回：{answer[:12]!r}）"


load_dotenv(".env")
client = OpenAI(api_key=os.environ["LLM_API_KEY"],
                base_url=os.environ["LLM_BASE_URL"])
for q in ["我要退款", "東西寄到哪了？", "不想要了可以退嗎", "嗨"]:
    print(f"{q}｜規則：{by_rule(q)}｜模型：{by_model(client, q)}")
