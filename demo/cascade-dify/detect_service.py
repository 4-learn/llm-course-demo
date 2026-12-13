"""選修 E11：把影像課的瑕疵模型包成 POST /detect，給級聯（Dify 版）的 HTTP 節點呼叫。

接上〈影像AI進階實戰〉Action 3-6 的進度：
- 權重：影像課 repo 的 models/defect-best.pt（或你自己練的 models/defect-my.pt）
  用環境變數 YOLO_WEIGHTS 指過去。
- 套件：用影像課的 .venv（裡面已有 ultralytics、fastapi、uvicorn）；本 repo 不裝。
收什麼：body 直接放一張 JPEG（和影像課 /upload 一樣，Content-Type: image/jpeg）。
回什麼：{"conf": 最高信心值, "kind": 瑕疵種類, "latency_ms": 推論毫秒}；沒找到 → conf 0.0。
上傳的不是圖片 → 回 400，不進推論。

執行（在本 repo 根目錄，先 source 影像課的 .venv）：
    YOLO_WEIGHTS=../python-vision-ai-demo/models/defect-best.pt \
    python -m uvicorn --app-dir demo/cascade-dify detect_service:app --port 8010
另一個終端機：
    curl -H "Content-Type: image/jpeg" --data-binary @demo/cascade-dify/images/e01.jpg \
         localhost:8010/detect
    DETECT_URL=http://localhost:8010/detect python demo/cascade-dify/compare.py
【沒實測】這台備課機沒有 ultralytics／權重檔，本檔只做過 py_compile。
"""

import os
import time

import cv2
import numpy as np
from fastapi import Body, FastAPI, HTTPException
from ultralytics import YOLO

app = FastAPI()
model = YOLO(os.environ["YOLO_WEIGHTS"], task="detect")   # 啟動時載一次


@app.post("/detect")
def detect(data: bytes = Body(media_type="image/jpeg")):
    image = cv2.imdecode(np.frombuffer(data, np.uint8), cv2.IMREAD_COLOR)
    if image is None:                                  # 解不開 → 不是圖片
        raise HTTPException(400, "上傳的不是圖片")
    t0 = time.perf_counter()
    # conf=0.01：低分的框也要留著，級聯才分得出「中間那一段」
    r = model.predict(image, imgsz=320, conf=0.01, verbose=False)[0]
    ms = (time.perf_counter() - t0) * 1000
    found = [(model.names[int(c)], round(s, 2))        # 同影像課 find_defects
             for c, s in zip(r.boxes.cls.tolist(), r.boxes.conf.tolist())]
    kind, conf = max(found, key=lambda x: x[1], default=("", 0.0))
    return {"conf": conf, "kind": kind, "latency_ms": round(ms, 1)}
