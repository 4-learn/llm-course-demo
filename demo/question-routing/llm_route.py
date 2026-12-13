"""規則漏掉同義語時，請模型分類；但模型的回覆一樣要過程式這一關。

只接受四個合法答案；其他回覆一律走人工確認。
只送合成文字。需要 .env（見 README），在 repo 根目錄執行：
    python demo/question-routing/llm_route.py
"""

import os

from dotenv import load_dotenv
from openai import OpenAI

LABELS = ["退貨庫", "訂單庫", "兩者都有", "未知"]  # 合法答案


def ask(client, q):
    prompt = (f"把客服問題分到其中一類：{'、'.join(LABELS)}。"
              f"只回類別名稱，不要解釋。\n問題：{q}")
    r = client.chat.completions.create(
        model=os.environ["LLM_MODEL"],
        messages=[{"role": "user", "content": prompt}],
        max_completion_tokens=2048,
    )
    ans = (r.choices[0].message.content or "").strip()
    return ans if ans in LABELS else f"人工確認（模型回 {ans[:10]!r}）"


load_dotenv(".env")
client = OpenAI(api_key=os.environ["LLM_API_KEY"],
                base_url=os.environ["LLM_BASE_URL"])
for q in ["商品不想要了", "退款後訂單還會配送嗎？", "你們週末有開嗎？"]:
    print(f"{q} -> {ask(client, q)}")
