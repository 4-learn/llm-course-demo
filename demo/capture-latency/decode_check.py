"""選修 E12（進階）：講義列的 httpx.get 抓 /capture、cv2.imdecode 解 JPEG。

對象仍是本機假相機 fake_cam.py（合成圖、延遲模擬），不是真的 ESP32-CAM。
需要 httpx（pip install httpx）和 opencv-python-headless
（demo/defect-inspection/requirements.txt 有 opencv）。
在 repo 根目錄執行：
    python demo/capture-latency/decode_check.py
"""

import sys
import time

import cv2
import httpx
import numpy as np

sys.path.insert(0, "demo/capture-latency")
from fake_cam import start  # noqa: E402

base = start()
t0 = time.perf_counter_ns()
r = httpx.get(base + "/capture", timeout=3)            # 抓一張 JPEG
t1 = time.perf_counter_ns()
buf = np.frombuffer(r.content, dtype=np.uint8)          # bytes → 數字陣列
img = cv2.imdecode(buf, cv2.IMREAD_COLOR)               # 解成圖（照抄就好）
t2 = time.perf_counter_ns()
print("狀態碼", r.status_code, "｜", len(r.content), "bytes")
print("解出來的圖：高、寬、色", img.shape)
print(f"capture+network {(t1 - t0) // 1_000_000} ms | "
      f"decode {(t2 - t1) // 1_000_000} ms")
