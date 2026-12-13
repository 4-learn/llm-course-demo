"""選修 E15 最小範例：用 OpenCV 把一張圖「變差」四種方式，看數字怎麼變。

圖是程式自己畫的（模擬）：64×64 灰色背景，中間一條亮線當刮痕。
需要 opencv-python-headless、numpy。在 repo 根目錄執行：
    python basics/be15_degrade.py
"""

import cv2
import numpy as np

img = np.full((64, 64), 120, dtype=np.uint8)  # 灰色背景，亮度 120
img[30:33, 10:54] = 230                       # 一條 3 像素寬的亮線


def report(name, x):
    # 形狀、最亮、背景（中位數）、亮線比背景亮多少
    bg = int(np.median(x))
    print(f"{name:<9} {x.shape} 最亮 {x.max()} 背景 {bg}"
          f" 差 {int(x.max()) - bg}")


report("原圖", img)
small = cv2.resize(img, (16, 16), interpolation=cv2.INTER_AREA)
report("縮小", small)                              # 縮成 16×16
report("縮回", cv2.resize(small, (64, 64)))        # 再放大回 64×64
report("暗光", cv2.convertScaleAbs(img, alpha=0.4))  # 每格 ×0.4
report("模糊", cv2.GaussianBlur(img, (9, 9), 0))     # 9×9 高斯模糊
q = [cv2.IMWRITE_JPEG_QUALITY, 10]                 # 品質 10
ok, buf = cv2.imencode(".jpg", img, q)
print("JPEG 檔案", len(buf), "bytes")              # 壓縮後多大
report("JPEG", cv2.imdecode(buf, cv2.IMREAD_GRAYSCALE))
