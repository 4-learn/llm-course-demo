"""選修 E02 最小範例：一張小遮罩 → 輪廓 → 框 → YOLO 一行。

需要 opencv-python-headless（見 demo/defect-inspection/requirements.txt）。
在 repo 根目錄執行：
    python basics/be02_mask_box.py
"""

import cv2
import numpy as np

# 1. 做一張 100×100 的全黑遮罩（0＝黑＝正常）
mask = np.zeros((100, 100), dtype=np.uint8)
mask[30:50, 20:60] = 255      # 第 30–49 列、第 20–59 行塗白

# 2. findContours：找出每一塊白色的外框線
contours, _ = cv2.findContours(mask, cv2.RETR_EXTERNAL,
                               cv2.CHAIN_APPROX_SIMPLE)
print("找到幾塊：", len(contours))

# 3. boundingRect：包成方框（左上 x, y、寬 w、高 h）
x, y, w, h = cv2.boundingRect(contours[0])
print("框（像素）：", x, y, w, h)

# 4. 換成 YOLO：中心和寬高都除以圖的寬高 → 0～1
H, W = mask.shape
cx, cy = (x + w / 2) / W, (y + h / 2) / H
print("YOLO 一行：",
      f"0 {cx:.4f} {cy:.4f} {w / W:.4f} {h / H:.4f}")
