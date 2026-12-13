"""E05：把 6 張測試圖真的送給地端看圖模型（VLM），再檢查回覆是不是合法 JSON。

需要在老師的 Mac 上跑（Ollama 的 OpenAI 相容端點），這台沒有就會清楚失敗，
不會編造回覆。圖片轉 data URL 的方法同 encode_images.py。
.env 要多加兩行（模型名上 Mac 後確認，要選「看得懂圖」的模型）：
    LOCAL_BASE_URL=http://localhost:11434/v1
    LOCAL_VLM_MODEL=<待定：上 Mac 後確認>
原始回覆會存成 demo/vlm-json-check/vlm_replies_<模式>.json，之後可離線重檢。
回覆每次可能不同。在 repo 根目錄執行（模式：loose 或 strict，不寫就是 strict）：
    python demo/vlm-json-check/ask_vlm.py loose
    python demo/vlm-json-check/ask_vlm.py strict
"""

import base64
import json
import os
import sys
from pathlib import Path

from dotenv import load_dotenv
from openai import APIConnectionError, APIStatusError, OpenAI

TEST = Path("demo/defect-inspection/fake_mvtec/bottle/test")
PICKS = ["good/003", "good/007", "good/011",
         "scratch/002", "scratch/008", "scratch/015"]
KEYS = {"defect", "confidence", "evidence"}       # 規定的三個欄位
ALLOWED = ("yes", "no", "unknown")                # defect 只能三選一

PROMPTS = {
    # 寬鬆：只說要哪些欄位，沒說要 JSON
    "loose": "你是產品外觀檢查員。看這張圖，告訴我有沒有瑕疵，"
             "回答 defect、confidence、evidence。",
    # 嚴格：只能一行 JSON、值的格式講死、看不清楚要回 unknown
    "strict": "你是產品外觀檢查員。看這張圖判斷有沒有刮痕。\n"
              "只回一行 JSON，不要加 ``` 或任何其他文字：\n"
              '{"defect": "yes 或 no 或 unknown", '
              '"confidence": 0 到 100 的整數, '
              '"evidence": "圖上的根據（中文）"}\n'
              "看不清楚或不是產品照片，defect 就填 unknown。",
}


def to_data_url(path):
    b64 = base64.b64encode(path.read_bytes()).decode()   # 圖 → 文字
    return "data:image/png;base64," + b64                # 加檔案類型


def check(raw):
    """回覆文字 → yes／no／unknown；不合格式就回 None（不猜）。
    confidence 的範圍檢查留給 E06（pydantic）。"""
    try:
        row = json.loads(raw)                     # 文字 → dict
    except json.JSONDecodeError:
        return None                               # 不是 JSON
    if not isinstance(row, dict) or set(row) != KEYS:
        return None                               # 欄位不對
    if row["defect"] not in ALLOWED:
        return None                               # 不在三選一
    return row["defect"]


load_dotenv(".env")
base_url = os.environ.get("LOCAL_BASE_URL", "http://localhost:11434/v1")
model = os.environ.get("LOCAL_VLM_MODEL", "")
if not model:
    sys.exit("請在 .env 加上 LOCAL_VLM_MODEL=<看圖模型名稱>（上 Mac 後確認）")
client = OpenAI(base_url=base_url, api_key="ollama",   # Ollama 不檢查金鑰
                timeout=180, max_retries=0)

mode = sys.argv[1] if len(sys.argv) > 1 else "strict"
replies, valid, correct = {}, 0, 0
for pick in PICKS:
    path = TEST / f"{pick}.png"
    name = pick.replace("/", "_test_") + ".png"   # good_test_003.png
    content = [{"type": "text", "text": PROMPTS[mode]},
               {"type": "image_url",
                "image_url": {"url": to_data_url(path)}}]
    try:
        reply = client.chat.completions.create(
            model=model,
            messages=[{"role": "user", "content": content}],
        ).choices[0].message.content or ""
    except APIConnectionError:
        sys.exit(f"連不到地端模型，請確認 Ollama 已啟動（{base_url}）")
    except APIStatusError as err:
        sys.exit(f"地端模型回錯誤 {err.status_code}：請確認 LOCAL_VLM_MODEL"
                 f"={model} 已下載、而且看得懂圖")
    replies[name] = reply                         # 原始回覆先存
    got = check(reply.strip())
    answer = "no" if name.startswith("good") else "yes"   # 檔名就是答案
    valid += got is not None
    correct += got == answer
    mark = "✓" if got == answer else "✗"
    print(f"{mark} {name:21} 答案={answer:3} 回覆={got}")

out = Path(f"demo/vlm-json-check/vlm_replies_{mode}.json")
out.write_text(json.dumps(replies, ensure_ascii=False, indent=1) + "\n")
print(f"json_valid: {valid}/6｜correct: {correct}/6")
print("模型：", model, "｜原始回覆存到", out)
