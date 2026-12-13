"""這具壞了：corpses/le10/yolo_service.py

只壞一個地方。修好後，跑 python corpses/le10/p10_test_service.py
的輸出要和 python demo/yolo-service/p10_test_service.py 一模一樣。

原本用途：POST /detect 收一張圖，回 filename／conf／box／latency_ms；
不是圖片就回 400。detect() 是「模擬 YOLO」（numpy 找暗色刮痕），不是真模型。
"""

import io
import time

import numpy as np
from fastapi import FastAPI, HTTPException, UploadFile
from PIL import Image, UnidentifiedImageError

app = FastAPI()


def detect(img):
    """【模擬 YOLO】回傳 (conf, box)；找不到就 (0.0, [])。"""
    a = np.asarray(img.convert("L"), dtype=float)    # 轉灰階數字表
    h, w = a.shape
    p = np.pad(a, 1, mode="edge")                    # 3×3 平均，壓掉雜訊
    s = sum(p[i:i + h, j:j + w] for i in range(3) for j in range(3)) / 9
    dark = np.median(s) - s                          # 比背景暗多少
    ys, xs = np.nonzero(dark > 15)                   # 暗超過 15 的像素
    if len(xs) == 0:
        return 0.0, []
    conf = min(0.99, float(dark[ys, xs].mean()) / 100)
    box = [int(xs.min()), int(ys.min()), int(xs.max()), int(ys.max())]
    return round(conf, 2), box


@app.post("/detect")
async def detect_api(file: UploadFile):
    data = await file.read()                         # 收到的檔案 → bytes
    try:
        img = Image.open(io.BytesIO(data))           # bytes 當成圖片打開
        img.load()                                   # 真的解碼一次
    except (UnidentifiedImageError, OSError):
        HTTPException(400, "上傳的不是圖片")          # 不進推論
    t0 = time.perf_counter()                         # 計時起點：解碼完
    conf, box = detect(img)                          # 推論
    ms = (time.perf_counter() - t0) * 1000           # 計時終點：推論完
    return {"filename": file.filename, "conf": conf,
            "box": box, "latency_ms": round(ms, 1)}

# 換成真 YOLO（沒實測，需要 ultralytics 與權重檔）：
#   from ultralytics import YOLO; model = YOLO("best.pt")
#   r = model.predict(img, verbose=False)[0]
#   最高分那個框：r.boxes.conf.argmax()，再取 r.boxes.xyxy
