"""選修 E07：同一組 16 張測試圖，YOLO 和「VLM 替身」各判一次，記下答案和延遲。

- YOLO：用 E03 的教師權重 teacher.pt 真的推論（只有 CPU 也能跑）。
  有任何一個框（conf >= 0.25）就判成 yes（有瑕疵），沒有框就是 no。
- VLM：這是「模擬」。備課機器沒有 GPU、沒有地端 VLM，
  送出去的是手寫的「看圖描述」（文字替身），不是圖片；回覆用 E06 的
  vlm_schema.to_label 驗證，不合法一律 unknown。
- 圖片是 make_fake_mvtec.py 畫的模擬刮痕圖（不是真的 MVTec AD）。
結果存到 demo/model-compare/records.json，給 compare.py 離線計分。
需要 .env、ultralytics、pydantic。回覆和延遲每次可能不同。
先跑 E01–E03 的 make_fake_mvtec.py、split_dataset.py、mask_to_yolo.py、
train_teacher_weights.py。在 repo 根目錄執行：
    python demo/model-compare/run_both.py
"""

import json
import os
import sys
import time
from pathlib import Path

from dotenv import load_dotenv
from openai import OpenAI
from ultralytics import YOLO

sys.path.append("demo/vlm-json-check")      # 借用 E06 的驗證函式（照抄就好）
from vlm_schema import to_label             # noqa: E402

TEST = Path("demo/defect-inspection/yolo_data/images/test")
OUT = Path("demo/model-compare/records.json")
CONF = 0.25                                 # YOLO 門檻（ultralytics 預設值）

# 每張測試圖的「看圖描述」：照著圖手寫的文字替身（模擬 VLM 看到的東西）
DESC = {
    "good_test_002": "灰色金屬表面，寬直條紋路，明暗很淡，沒有其他線條。",
    "good_test_014": "灰色金屬表面，直條紋路清楚，有細小顆粒雜訊。",
    "good_train_005": "灰色金屬表面，直條紋路很密，對比明顯。",
    "good_train_006": "灰色金屬表面，寬直條紋路，左邊有一條比較亮的直帶。",
    "good_train_009": "灰色金屬表面，直條紋路，整體有點偏暗。",
    "good_train_017": "灰色金屬表面，直條紋路很密，有幾條特別亮的細直帶。",
    "good_train_022": "灰色金屬表面，寬直條紋路，亮度有點不均勻。",
    "good_train_033": "灰色金屬表面，直條紋路，有細小顆粒雜訊。",
    "good_train_042": "灰色金屬表面，直條紋路很密，對比明顯。",
    "good_train_044": "灰色金屬表面，寬直條紋路，中間偏亮。",
    "good_train_052": "灰色金屬表面，直條紋路，有細小顆粒雜訊。",
    "good_train_055": "灰色金屬表面，寬直條紋路，明暗很淡。",
    "scratch_test_017": "灰色金屬表面，直條紋路，右下方有一條白色斜線。",
    "scratch_test_020": "灰色金屬表面，直條紋路，中間偏右有一條很細的白色直線，"
                        "方向和紋路一樣。",
    "scratch_test_023": "灰色金屬表面，左上有一條短白斜線，右下有一條較長的白斜線。",
    "scratch_test_027": "灰色金屬表面，左上有一條白色斜線，右下有一小段白色粗線。",
}

PROMPT = """你是產品外觀檢查員。根據描述判斷有沒有瑕疵（刮痕）。
正常品本來就有直條紋路和雜訊，那不算瑕疵。
只回一行 JSON，不要加 ``` 或其他文字：
{"defect": "yes|no|unknown", "confidence": 0到100的整數, "evidence": "根據"}
沒把握就填 unknown。
描述："""


def ask_yolo(model, path):
    t0 = time.perf_counter()                           # 開始計時
    r = model(path, conf=CONF, verbose=False)[0]       # 一張圖 → 一份結果
    ms = (time.perf_counter() - t0) * 1000             # 經過幾毫秒
    pred = "yes" if len(r.boxes) > 0 else "no"         # 有框就是有瑕疵
    return pred, round(ms, 1)


def ask_vlm(client, text):
    t0 = time.perf_counter()
    reply = client.chat.completions.create(
        model=os.environ["LLM_MODEL"],
        messages=[{"role": "user", "content": PROMPT + text}],
        max_completion_tokens=4096,
    ).choices[0].message.content or ""
    ms = (time.perf_counter() - t0) * 1000
    pred, _ = to_label(reply.strip())                  # 不合法 → unknown
    return pred, round(ms, 1), reply.strip()


load_dotenv(".env")
client = OpenAI(api_key=os.environ["LLM_API_KEY"],
                base_url=os.environ["LLM_BASE_URL"])
model = YOLO("demo/defect-inspection/teacher.pt")
paths = sorted(TEST.glob("*.png"))
model(paths[0], verbose=False)                         # 暖機：第一次比較慢，不計時

records = []
for path in paths:
    name = path.stem
    truth = "yes" if name.startswith("scratch") else "no"   # 正確答案看檔名
    y_pred, y_ms = ask_yolo(model, path)
    v_pred, v_ms, raw = ask_vlm(client, DESC[name])
    records.append({"image_id": name, "truth": truth,
                    "yolo": y_pred, "yolo_ms": y_ms,
                    "vlm": v_pred, "vlm_ms": v_ms, "vlm_raw": raw})
    print(f"{name:17} 答案={truth:3} yolo={y_pred:3} {y_ms:6.1f} ms  "
          f"vlm={v_pred:7} {v_ms:7.0f} ms")

OUT.write_text(json.dumps(records, ensure_ascii=False, indent=1) + "\n")
print("模型：", os.environ["LLM_MODEL"], "｜存到", OUT)
