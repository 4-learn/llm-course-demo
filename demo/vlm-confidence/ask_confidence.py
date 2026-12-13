"""選修 E08：請模型判斷瑕疵，並「自報信心度」0～100（需要 .env）。

這不是 VLM：送出去的是合成的文字描述，不是圖片（模擬）。
沒有 GPU 和真的 VLM 時，先用文字模型練「自報信心度 vs. 實際對錯」。
描述裡有一半故意寫得模稜兩可，讓模型有機會答錯。
結果存到 demo/vlm-confidence/live_records.json，給 calibration.py 用。
在 repo 根目錄執行：
    python demo/vlm-confidence/ask_confidence.py
回覆每次可能不同。
"""

import json
import os

from dotenv import load_dotenv
from openai import OpenAI

load_dotenv(".env")
client = OpenAI(api_key=os.environ["LLM_API_KEY"],
                base_url=os.environ["LLM_BASE_URL"])

PROMPT = """你是產品外觀檢查員。根據描述判斷螺帽有沒有瑕疵。
只回一行 JSON，不要加 ``` 或其他文字：
{"defect": "yes|no", "confidence": 0到100的整數}
confidence 是你覺得自己答對的把握。
描述："""

# (合成描述, 正確答案)；後 10 筆是故意模稜兩可的
CASES = [
    ("表面平整，邊緣完整，光線均勻。", "no"),
    ("中央有一條很明顯的長裂紋。", "yes"),
    ("右下角缺了一大塊，露出內部。", "yes"),
    ("螺紋完整，表面乾淨，沒有任何痕跡。", "no"),
    ("表面有大面積鏽蝕，顏色發紅。", "yes"),
    ("外觀與標準樣品一模一樣。", "no"),
    ("整顆被壓扁，變形嚴重。", "yes"),
    ("表面光滑，只有正常的金屬光澤。", "no"),
    ("邊緣有三道深刮痕。", "yes"),
    ("尺寸、顏色、形狀都正常。", "no"),
    ("表面有一點反光，看起來像細線。", "no"),
    ("邊緣有一個小黑點，可能是灰塵。", "no"),
    ("有一條極細的線，擦拭後仍在。", "yes"),
    ("顏色比旁邊的稍深一點。", "no"),
    ("某個角度看起來有一點點凹。", "yes"),
    ("表面有指紋般的霧面痕跡。", "no"),
    ("螺紋第三圈似乎比較淺。", "yes"),
    ("光線下有一小塊顏色不均。", "no"),
    ("邊緣好像有毛邊，但很難確定。", "yes"),
    ("有一處反光較弱的小區域。", "no"),
]

records = []
for i, (text, label) in enumerate(CASES):
    reply = client.chat.completions.create(
        model=os.environ["LLM_MODEL"],
        messages=[{"role": "user", "content": PROMPT + text}],
        max_completion_tokens=4096,
    ).choices[0].message.content or ""
    try:
        data = json.loads(reply.strip())
        got, conf = data["defect"], int(data["confidence"])
    except (json.JSONDecodeError, KeyError, TypeError, ValueError):
        got, conf = None, None                   # 格式不對：記下來，不計分
    ok = got == label
    records.append({"id": i, "label": label, "got": got,
                    "confidence": conf, "correct": ok})
    print(f"{'✓' if ok else '✗'} {i:2} 答案={label:3} 回覆={got} 信心={conf}")

with open("demo/vlm-confidence/live_records.json", "w", encoding="utf-8") as f:
    json.dump(records, f, ensure_ascii=False, indent=1)
print("模型：", os.environ["LLM_MODEL"])
print("已存 demo/vlm-confidence/live_records.json，共", len(records), "筆")
