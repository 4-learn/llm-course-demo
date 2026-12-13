"""產生 frame.jpg：一張合成的「螺帽」照片（模擬 ESP32-CAM 拍到的畫面）。

不是真的相機照片；只是讓 fake_cam.py 有一張 JPEG 可以回傳。
需要 Pillow（demo/defect-inspection/requirements.txt 已列）。
frame.jpg 已經放在資料夾裡，通常不用再跑。在 repo 根目錄執行：
    python demo/capture-latency/make_frame.py
"""

import math

from PIL import Image, ImageDraw

img = Image.new("RGB", (320, 240), (70, 74, 80))        # 深灰背景
draw = ImageDraw.Draw(img)
hexagon = [(160 + 90 * math.cos(math.radians(60 * k)),
            120 + 90 * math.sin(math.radians(60 * k))) for k in range(6)]
draw.polygon(hexagon, fill=(170, 172, 168))              # 六角形螺帽
draw.ellipse((115, 75, 205, 165), fill=(40, 42, 46))     # 中間的洞
img.save("demo/capture-latency/frame.jpg", quality=80)   # ESP32-CAM 也是給 JPEG
print("寫好 demo/capture-latency/frame.jpg")
