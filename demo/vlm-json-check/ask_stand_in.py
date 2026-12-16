"""E05：6 張圖的「文字替身」送給模型，看回覆是不是 JSON（需要 .env）。

這是模擬：備課機器沒有 GPU、沒有地端 VLM，送出去的是合成的
「看圖描述」，不是圖片。圖片要怎麼放進訊息，見 encode_images.py。
回覆會存成 replies_<模式>.json，給 count_json.py 離線檢查。
在 repo 根目錄執行（模式：loose 或 strict，不寫就是 loose）：
    python demo/vlm-json-check/ask_stand_in.py loose
    python demo/vlm-json-check/ask_stand_in.py strict
"""

import json
import os
import sys
from pathlib import Path

from dotenv import load_dotenv
from openai import OpenAI

load_dotenv(".env")
client = OpenAI(api_key=os.environ["LLM_API_KEY"],
                base_url=os.environ["LLM_BASE_URL"])

PROMPTS = {
    # 寬鬆：只說要哪些欄位，沒說要 JSON、沒說值長什麼樣
    "loose": "你是產品外觀檢查員。看這張圖的描述，"
             "告訴我有沒有瑕疵，回答 defect、confidence、evidence。\n描述：",
    # 嚴格：只能一行 JSON、欄位和值都講死、不准加 ```
    "strict": "你是產品外觀檢查員。根據描述判斷有沒有瑕疵。\n"
              "只回一行 JSON，不要加 ``` 或任何其他文字：\n"
              '{"defect": "yes 或 no 或 unknown", '
              '"confidence": 0 到 100 的整數, '
              '"evidence": "描述裡的根據（中文）"}\n描述：',
}

# (圖檔名, 合成的看圖描述)：照著 fake_mvtec 的圖手寫的替身
CASES = [
    ("good_test_003.png", "灰色金屬表面，直條紋路均勻，沒有任何線條。"),
    ("good_test_007.png", "灰色金屬表面，直條紋路，亮度有點不均勻。"),
    ("good_test_011.png", "灰色金屬表面，直條紋路，有細小顆粒雜訊。"),
    ("scratch_test_002.png", "灰色金屬表面，正中央有一條短短的白色斜線。"),
    ("scratch_test_008.png", "灰色金屬表面，中間偏右有一條白色斜線。"),
    ("scratch_test_015.png", "灰色金屬表面，左上和右下各有一條長白線。"),
]

mode = sys.argv[1] if len(sys.argv) > 1 else "loose"   # 指令後面的字
replies = {}
for name, text in CASES:
    reply = client.chat.completions.create(
        model=os.environ["LLM_MODEL"],
        messages=[{"role": "user", "content": PROMPTS[mode] + text}],
        max_completion_tokens=2048,
    ).choices[0].message.content or ""
    replies[name] = reply                          # 原始回覆先存起來
    first = reply.strip().splitlines()[0] if reply.strip() else "(空)"
    print(f"{name:21} {first[:40]}")

out = Path(f"demo/vlm-json-check/replies_{mode}.json")
out.write_text(json.dumps(replies, ensure_ascii=False, indent=1) + "\n")
print("模型：", os.environ["LLM_MODEL"], "｜存到", out)
