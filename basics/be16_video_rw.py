"""選修 E16 最小範例：用 cv2.VideoWriter 寫 3 張進 mp4，再用 cv2.VideoCapture 讀回來。

畫面是程式自己畫的（模擬）：亮度 0、100、200 的純色小圖。
會在 basics/ 產生 be16_tiny.mp4（可以刪）。
需要 opencv-python-headless、numpy。在 repo 根目錄執行：
    python basics/be16_video_rw.py
"""

import cv2
import numpy as np

path = "basics/be16_tiny.mp4"
fourcc = cv2.VideoWriter_fourcc(*"mp4v")  # mp4 的編碼方式
out = cv2.VideoWriter(path, fourcc, 5, (64, 48))  # (寬, 高)
for level in [0, 100, 200]:
    frame = np.full((48, 64, 3), level, np.uint8)  # (高,寬,3)
    out.write(frame)  # 寫一張
out.release()  # 關檔：檔案才完整
print("1. 寫好", path)

cap = cv2.VideoCapture(path)  # 打開影片檔
print("2. 共", int(cap.get(cv2.CAP_PROP_FRAME_COUNT)), "張")
while True:
    ok, frame = cap.read()  # 讀下一張
    if not ok:  # 讀完了：ok 是 False
        print("4. 讀完了，ok =", ok)
        break
    print("3.", frame.shape, "平均亮度", round(frame.mean()))
cap.release()
