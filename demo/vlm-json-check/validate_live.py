"""E05：真的呼叫模型，再用 VLMAnswer 驗證每一則回覆（需要 .env）。

這不是 VLM：送出去的是合成的文字描述，不是圖片（同 E04 的 text_stand_in.py）。
目的：看真實模型回覆裡，有幾則過不了規格；過不了的一律 unknown。
回覆每次可能不同。在 repo 根目錄執行：
    python demo/vlm-json-check/validate_live.py
"""

import os

from dotenv import load_dotenv
from openai import OpenAI

from vlm_schema import to_label

load_dotenv(".env")
client = OpenAI(api_key=os.environ["LLM_API_KEY"],
                base_url=os.environ["LLM_BASE_URL"])

PROMPT = """你是產品外觀檢查員。根據描述判斷有沒有瑕疵。
只回一行 JSON，不要加 ``` 或其他文字：
{"defect": "yes|no|unknown", "confidence": 0到100的整數, "evidence": "根據"}
描述："""

texts = ["金屬螺帽，表面平整，邊緣完整。",
         "金屬螺帽，中央有一條細長裂紋。",
         "畫面嚴重失焦，只看得到灰色色塊。",
         "一隻橘貓趴在桌上。"]

for text in texts:
    reply = client.chat.completions.create(
        model=os.environ["LLM_MODEL"],
        messages=[{"role": "user", "content": PROMPT + text}],
        max_completion_tokens=4096,
    ).choices[0].message.content or ""
    label, why = to_label(reply.strip())        # 驗證，不合法 → unknown
    print(f"{label:8} {why:16} {reply.strip()[:40]}")
