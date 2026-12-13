"""讓模型把「查詢逾時」寫成客氣的回覆，再用程式檢查它有沒有說錯話。

逾時只代表「這次沒查到結果」，回覆不能說活動不存在、不能編時間。
模型負責把句子寫順；程式負責檢查禁語與必要資訊。
只送合成文字。需要 .env（見 README），在 repo 根目錄執行：
    python demo/chat-routing/model_reply_check.py
"""

import os

from dotenv import load_dotenv
from openai import OpenAI

result = {"status": "timeout", "name": "跨年晚會"}  # 後端給的結果（合成）
prompt = ("你是活動查詢小幫手。後端查詢結果如下（JSON）："
          f"{result}\n請用一句繁體中文回覆使用者，30 字以內。")

load_dotenv(".env")
client = OpenAI(api_key=os.environ["LLM_API_KEY"],
                base_url=os.environ["LLM_BASE_URL"])
r = client.chat.completions.create(
    model=os.environ["LLM_MODEL"],
    messages=[{"role": "user", "content": prompt}],
    max_completion_tokens=2048,
)
reply = (r.choices[0].message.content or "").strip()
print("模型回覆：", reply)
print("提到活動名稱：", "✓" if result["name"] in reply else "✗")
bad = [w for w in ("不存在", "取消", "沒有這個活動") if w in reply]
print("誤導用語：", bad if bad else "無 ✓")
has_time = any(ch.isdigit() for ch in reply)
print("自己編了時間：", "是 ✗" if has_time else "否 ✓")
