"""選修 E09：請「地端 VLM」看圖判斷瑕疵，並自報信心度 0～100（需要 Mac 上的 Ollama）。

每張圖問一次，記下：正確答案、VLM 的回答、自報信心度、對不對，
存到 demo/vlm-confidence/vlm_records.json，再交給 calibration_bins.py 分箱。
圖片：預設用 E05 的模擬圖（先跑 demo/defect-inspection/make_fake_mvtec.py）；
也可以用 VLM_IMAGE_DIR 指向影像課的測試圖資料夾（子資料夾 good＝良品，其他＝瑕疵）。
.env 要有（模型名稱待定：上 Mac 後確認）：
    LOCAL_BASE_URL=http://localhost:11434/v1
    LOCAL_VLM_MODEL=<待定：上 Mac 後確認>
連不到地端模型會直接結束，不會假造回覆。在 repo 根目錄執行：
    python demo/vlm-confidence/ask_vlm_confidence.py
回覆每次可能不同。
"""

import base64
import json
import os
import sys
from pathlib import Path

from dotenv import load_dotenv
from openai import APIConnectionError, OpenAI

PROMPT = """你是產品外觀檢查員。看這張圖，判斷有沒有瑕疵（刮痕、裂紋、缺角）。
只回一行 JSON，不要加 ``` 或其他文字：
{"defect": "yes|no", "confidence": 0到100的整數}
confidence 是你覺得自己答對的把握。"""

load_dotenv(".env")
base_url = os.environ.get("LOCAL_BASE_URL", "http://localhost:11434/v1")
model = os.environ.get("LOCAL_VLM_MODEL", "")
if not model or "待定" in model:
    sys.exit("請先在 .env 設定 LOCAL_VLM_MODEL（地端 VLM 名稱，上 Mac 後確認）")

folder = Path(os.environ.get(
    "VLM_IMAGE_DIR", "demo/defect-inspection/fake_mvtec/bottle/test"))
images = sorted(folder.glob("*/*.png"))
if not images:
    sys.exit(f"{folder} 沒有圖；先跑 make_fake_mvtec.py 或設定 VLM_IMAGE_DIR")

# Ollama 不檢查金鑰，但 OpenAI 套件規定要填一個字串
client = OpenAI(api_key="ollama", base_url=base_url, timeout=120)


def to_data_url(path):
    """圖檔 → data URL（E05 學過）。"""
    b64 = base64.b64encode(path.read_bytes()).decode()
    return "data:image/png;base64," + b64


def ask(content):
    """把一則訊息送給地端 VLM，回傳它的文字回覆。"""
    r = client.chat.completions.create(
        model=model, messages=[{"role": "user", "content": content}])
    return r.choices[0].message.content or ""


records = []
for path in images:
    label = "no" if path.parent.name == "good" else "yes"   # 資料夾名＝答案
    url = to_data_url(path)
    content = [{"type": "text", "text": PROMPT},
               {"type": "image_url", "image_url": {"url": url}}]
    try:
        reply = ask(content)
    except APIConnectionError:
        sys.exit(f"連不到地端模型（{base_url}），請確認 Ollama 已啟動；沒有實測")
    try:
        data = json.loads(reply.strip())
        got, conf = data["defect"], int(data["confidence"])
    except (json.JSONDecodeError, KeyError, TypeError, ValueError):
        got, conf = None, None                  # 格式壞：記下來，不計分
    ok = got == label
    records.append({"id": path.name, "folder": path.parent.name,
                    "label": label, "got": got,
                    "confidence": conf, "correct": ok})
    print(f"{'✓' if ok else '✗'} {path.parent.name}/{path.name:8} "
          f"答案={label:3} 回覆={got} 信心={conf}")

out = "demo/vlm-confidence/vlm_records.json"
with open(out, "w", encoding="utf-8") as f:
    json.dump(records, f, ensure_ascii=False, indent=1)
print("模型：", model, "｜已存", out, "，共", len(records), "筆")
