"""請模型把複合問題拆成子問題清單（參數抽取），程式再檢查能不能進迭代。

模型的回覆是一串文字：先用 json.loads 變成 list，再檢查型別、項數。
只送合成文字。需要 .env（見 README），在 repo 根目錄執行：
    python demo/iterate-subquestions/extract_llm.py
"""

import json
import os

from dotenv import load_dotenv
from openai import OpenAI

MAX_ITEMS = 3


def extract(client, question):
    prompt = ("把下面的問題拆成獨立的子問題，只回 JSON 字串陣列，"
              "例如 [\"子問題1\", \"子問題2\"]，不要其他文字。\n問題：" + question)
    r = client.chat.completions.create(
        model=os.environ["LLM_MODEL"],
        messages=[{"role": "user", "content": prompt}],
        max_completion_tokens=2048,
    )
    return (r.choices[0].message.content or "").strip()


def check(raw):
    try:
        items = json.loads(raw)
    except json.JSONDecodeError:
        return "不是 JSON → 不進迭代"
    if not isinstance(items, list) or not items:
        return "不是有內容的清單 → 請補充"
    if not all(isinstance(x, str) for x in items):
        return "有項目不是文字 → 不進迭代"
    if len(items) > MAX_ITEMS:
        return f"{len(items)} 項，超過 {MAX_ITEMS} → 只處理前 {MAX_ITEMS} 項"
    return f"通過，{len(items)} 項"


load_dotenv(".env")
client = OpenAI(api_key=os.environ["LLM_API_KEY"],
                base_url=os.environ["LLM_BASE_URL"])
for q in ["想知道台北到高雄的交通方式，以及高雄有哪些夜市？",
          "你好",
          "高雄的夜市、住宿、天氣、美食和交通各是如何？"]:
    raw = extract(client, q)
    print(q)
    print("  模型回：", raw[:60])
    print("  檢查：", check(raw))
