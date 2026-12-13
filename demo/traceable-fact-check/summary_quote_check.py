"""請模型摘要已存下的頁面，每句附上原文引句；程式核對引句是否真的在頁面裡。

模擬「搜尋後摘要」型工具：模型讀的是 sources.json（合成頁面），不上網搜尋。
摘要是線索，不是證據：引句對不上的要回頭查；對得上的，也要人看摘要有沒有說過頭。回覆每次可能不同。
只送合成文字。需要 .env（見 README），在 repo 根目錄執行：
    python demo/traceable-fact-check/summary_quote_check.py
"""

import json
import os

from dotenv import load_dotenv
from openai import OpenAI

with open("demo/traceable-fact-check/sources.json", encoding="utf-8") as f:
    SOURCES = json.load(f)
page = "\n".join(SOURCES.values())          # 兩頁合在一起給模型讀

prompt = ("根據下面的活動資訊，寫 5 句摘要。只輸出 JSON 陣列，"
          '每個元素是 {"摘要": "...", "引句": "從原文逐字複製的一小段"}。\n\n'
          + page)

load_dotenv(".env")
client = OpenAI(api_key=os.environ["LLM_API_KEY"],
                base_url=os.environ["LLM_BASE_URL"])
r = client.chat.completions.create(
    model=os.environ["LLM_MODEL"],
    messages=[{"role": "user", "content": prompt}],
    max_completion_tokens=8192,  # 模型會先「想」，留足額度
)
text = (r.choices[0].message.content or "").strip()
text = text.removeprefix("```json").removeprefix("```").removesuffix("```")
try:
    items = json.loads(text)
except json.JSONDecodeError:
    print("模型沒有回合法 JSON，整份當作待確認：", text[:60])
    items = []

ok = 0
for it in items:
    found = isinstance(it, dict) and str(it.get("引句", "")) in page \
        and it.get("引句")
    ok += bool(found)
    mark = "✓ 引句對得上" if found else "✗ 原文找不到引句"
    if isinstance(it, dict):
        print(f"{mark}｜{it.get('摘要')}\n    引句：{it.get('引句')}")
    else:
        print(f"{mark}｜{it}")
print(f"\n{ok}/{len(items)} 句可追溯回原文")
