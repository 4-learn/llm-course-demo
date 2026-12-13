"""用「文字描述」代替圖片，練習要求模型回固定 JSON（需要 .env）。

這不是 VLM：送出去的是合成的文字描述，不是圖片。
目的是在沒有 GPU 的電腦上，先練「提示詞＋JSON 檢查」這一半。
在 repo 根目錄執行：
    python demo/vlm-json-check/text_stand_in.py
"""

import json
import os

from dotenv import load_dotenv
from openai import OpenAI

load_dotenv(".env")
client = OpenAI(api_key=os.environ["LLM_API_KEY"],
                base_url=os.environ["LLM_BASE_URL"])

PROMPT = """你是產品外觀檢查員。根據描述判斷有沒有瑕疵。
只回一行 JSON，不要加 ``` 或其他文字：
{"defect": "yes|no|unknown", "evidence": "描述裡的根據"}
看不清楚或不是產品，defect 一律填 unknown。
描述："""

# (合成描述, 正確答案)
cases = [
    ("金屬螺帽，表面平整，邊緣完整，光線均勻。", "no"),
    ("金屬螺帽，表面平整，有一點反光。", "no"),
    ("金屬螺帽，中央有一條細長裂紋。", "yes"),
    ("金屬螺帽，右下角缺了一小塊。", "yes"),
    ("畫面嚴重失焦，只看得到灰色色塊。", "unknown"),
    ("一隻橘貓趴在桌上。", "unknown"),
]

valid = correct = 0
for text, label in cases:
    reply = client.chat.completions.create(
        model=os.environ["LLM_MODEL"],
        messages=[{"role": "user", "content": PROMPT + text}],
        max_completion_tokens=4096,
    ).choices[0].message.content or ""
    try:
        got = json.loads(reply.strip())["defect"]
    except (json.JSONDecodeError, KeyError, TypeError):
        got = None
    valid += got in ("yes", "no", "unknown")
    correct += got == label
    print(f"{'✓' if got == label else '✗'} 答案={label:7} 回覆={got}")
print(f"json_valid: {valid}/6")
print(f"correct: {correct}/6")
