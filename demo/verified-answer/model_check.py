"""請模型根據合成來源寫短答，再用程式檢查它有沒有附來源、有沒有寫對。

模型負責寫句子；程式負責查證：答案裡要有最新官方來源的編號和時間。
只送合成文字。需要 .env（見 README），在 repo 根目錄執行：
    python demo/verified-answer/model_check.py
"""

import os

from dotenv import load_dotenv
from openai import OpenAI

SOURCES = [
    ("S1", "市府公告", "11-01", "活動週六上午十點開始。"),
    ("S2", "社群貼文", "11-03", "聽說活動改到下午兩點。"),
    ("S3", "市府更正", "11-05", "活動改為週六下午三點開始。"),
]
EXPECT_ID, EXPECT_TIME = "S3", "下午三點"  # 人工核對過的正解

lines = [f"[{i}] {who}（{d}）：{text}" for i, who, d, text in SOURCES]
prompt = ("根據下列來源，用一句繁體中文回答「活動幾點開始？」，"
          "句尾用 [編號] 標出依據的來源。\n" + "\n".join(lines))

load_dotenv(".env")
client = OpenAI(api_key=os.environ["LLM_API_KEY"],
                base_url=os.environ["LLM_BASE_URL"])
r = client.chat.completions.create(
    model=os.environ["LLM_MODEL"],
    messages=[{"role": "user", "content": prompt}],
    max_completion_tokens=2048,
)
reply = (r.choices[0].message.content or "").strip()
print("模型短答：", reply)
print("附上 S3 來源：", "✓" if f"[{EXPECT_ID}]" in reply else "✗")
print("時間寫對：", "✓" if EXPECT_TIME in reply else "✗")
print("提到傳言 S2：", "是" if "[S2]" in reply else "否")
