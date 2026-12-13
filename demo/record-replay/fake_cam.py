"""假的 ESP32-CAM（模擬）：一次給 25 張 160×120 的彩色影格。

沒有真的相機：畫面是程式畫的灰色背景，第 10～18 張有一條亮線（刮痕）滑過。
為了像真的鏡頭，每次「拍」都不一樣（模擬）：
  - 自動曝光會飄：每張整體亮度 × 0.55～1.0 的亂數
  - 感光雜訊：每個像素加一點亂數
不給 seed 就每次不同（像現場）；給 seed 就固定（只拿來做投影片的圖）。
給 p16_record_replay.py 用 import 叫起來，不用單獨執行。
"""

import numpy as np

W, H, N = 160, 120, 25          # 寬、高、張數
SCRATCH = range(10, 19)         # 第 10～18 張有刮痕（從 0 開始數）


def frames(seed=None):
    """一張一張產生 (影格, 這張有沒有刮痕)。"""
    rng = np.random.default_rng(seed)
    for i in range(N):
        img = np.full((H, W), 120.0)                 # 灰色背景
        if i in SCRATCH:
            x = 20 + (i - 10) * 12                   # 刮痕從左往右滑
            img[58:62, x:x + 40] = 205               # 4 像素寬的亮線
        img *= rng.uniform(0.55, 1.0)                # 曝光飄移（模擬）
        img += rng.normal(0, 4, img.shape)           # 感光雜訊（模擬）
        gray = np.clip(img, 0, 255).astype(np.uint8)
        bgr = np.dstack([gray, gray, gray])          # VideoWriter 要 3 色
        yield bgr, i in SCRATCH
