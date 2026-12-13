"""選修 E10：把「偵測」包成 HTTP 服務（FastAPI）。

POST /detect 收一張圖 → 回傳 filename、最高信心度 conf、框 box、latency_ms。
上傳的不是圖片 → 回 400，不進推論。

【模擬】這台機器沒有 GPU，也不裝 ultralytics／torch，所以 detect()
不是真的 YOLO：它用 numpy 找「比背景暗很多」的像素，框起來，
暗得越多 conf 越高。服務的外殼（收檔、檢查、回傳格式）和真 YOLO 版一樣，
換成真模型只要改 detect() 這一個函式（見檔尾註解）。

需要 fastapi、uvicorn、python-multipart、numpy、pillow。
先在 repo 根目錄跑 python demo/yolo-service/make_images.py 產生測試圖，再：
    cd demo/yolo-service
    uvicorn yolo_service:app --port 8010
另開一個終端機（同樣在 demo/yolo-service）：
    curl -F "file=@samples/scratch_test_008.png" localhost:8010/detect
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
        raise HTTPException(400, "上傳的不是圖片")    # 不進推論
    t0 = time.perf_counter()                         # 計時起點：解碼完
    conf, box = detect(img)                          # 推論
    ms = (time.perf_counter() - t0) * 1000           # 計時終點：推論完
    return {"filename": file.filename, "conf": conf,
            "box": box, "latency_ms": round(ms, 1)}

# 換成真 YOLO（沒實測，需要 ultralytics 與權重檔）：
#   from ultralytics import YOLO; model = YOLO("best.pt")
#   r = model.predict(img, verbose=False)[0]
#   最高分那個框：r.boxes.conf.argmax()，再取 r.boxes.xyxy
