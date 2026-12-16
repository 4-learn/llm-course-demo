"""選修 E07：用〈影像AI進階實戰〉練好的瑕疵模型，對同一組測試圖判 yes／no，記下延遲。

起點是影像課（Action 3-6）的成果，用環境變數指過來：
    YOLO_WEIGHTS  影像課的權重，例如 ../python-vision-ai-demo/models/defect-best.pt
    TEST_IMAGES   測試圖資料夾（YOLO 排法 images/test），例如影像課的 data/msdd/images/test
    DETECT_URL    （可選）已經開著的偵測服務網址（E11 的 detect_service.py）：POST 圖片位元組，回 {"conf": 最高信心, "kind": 種類}
都沒設：不跑模型，report.py 會改用 sample/yolo_synthetic.json（模擬）。
有任何一個框（conf >= 0.25）就判 yes。結果寫到 demo/model-compare/out/yolo.json。
需要 ultralytics（用 DETECT_URL 時不用）。在 repo 根目錄執行：
    YOLO_WEIGHTS=../python-vision-ai-demo/models/defect-best.pt python demo/model-compare/run_yolo.py
"""

import json
import os
import platform
import sys
import time
import urllib.request
from pathlib import Path

sys.path.append("demo/model-compare")          # 找得到 testset.py（照抄就好）
from testset import test_images                # noqa: E402

OUT = Path(os.environ.get("COMPARE_OUT", "demo/model-compare/out")) / "yolo.json"   # COMPARE_OUT 可改資料夾
CONF = 0.25                                    # 和影像課 find_defects 的預設一樣
IMGSZ = int(os.environ.get("YOLO_IMGSZ", "320"))   # 影像課瑕疵模型用 320
WEIGHTS = os.environ.get("YOLO_WEIGHTS", "")
URL = os.environ.get("DETECT_URL", "")


def by_weights(model, path):
    t0 = time.perf_counter()                               # 開始計時
    r = model.predict(str(path), conf=CONF, imgsz=IMGSZ, verbose=False)[0]
    ms = (time.perf_counter() - t0) * 1000                 # 經過幾毫秒
    top = max((float(c) for c in r.boxes.conf), default=0.0)   # 最高的框信心
    return ("yes" if len(r.boxes) > 0 else "no"), round(ms, 1), round(top, 2)


def by_service(path):
    req = urllib.request.Request(URL, data=path.read_bytes(),
                                 headers={"Content-Type": "image/jpeg"})
    t0 = time.perf_counter()
    with urllib.request.urlopen(req, timeout=30) as resp:  # 含網路來回
        found = json.loads(resp.read())                    # {"conf": 0.91, "kind": "Stain", ...}
    ms = (time.perf_counter() - t0) * 1000
    top = float(found.get("conf", 0))
    return ("yes" if top >= CONF else "no"), round(ms, 1), round(top, 2)


if not WEIGHTS and not URL:
    print("沒設 YOLO_WEIGHTS 也沒設 DETECT_URL：不跑模型")
    print("→ report.py 會改用 sample/yolo_synthetic.json（模擬）")
    sys.exit(0)

items = test_images()
if URL:
    ask, model_name = by_service, URL
else:
    from ultralytics import YOLO
    model = YOLO(WEIGHTS, task="detect")
    model.predict(str(items[0][0]), imgsz=IMGSZ, verbose=False)   # 暖機，不計時
    ask, model_name = (lambda p: by_weights(model, p)), Path(WEIGHTS).name

records = []
for path, truth in items:
    pred, ms, top = ask(path)
    records.append({"image_id": path.stem, "truth": truth,
                    "pred": pred, "conf": top, "ms": ms})
    print(f"{path.stem[:17]:17} 答案={truth:3} yolo={pred:3} conf={top:.2f} {ms:6.1f} ms")

OUT.parent.mkdir(exist_ok=True)
source = f"{model_name}，{len(items)} 張，{platform.system()} {platform.machine()}"
OUT.write_text(json.dumps({"source": source, "model": model_name,
                           "records": records}, ensure_ascii=False, indent=1) + "\n")
print("存到", OUT)
