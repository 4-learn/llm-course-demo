"""選修 E02 Workshop：把 YOLO 標註畫回原圖，檢查框的位置對不對。

先跑 mask_to_yolo.py。在 repo 根目錄執行：
    python demo/defect-inspection/draw_boxes.py scratch_test_003
輸出：demo/defect-inspection/yolo_data/check_<名稱>.png
"""

import sys
from pathlib import Path

import cv2

name = sys.argv[1] if len(sys.argv) > 1 else "scratch_test_003"
D = Path("demo/defect-inspection/yolo_data")
img_path = next(D.glob(f"images/*/{name}.png"))      # 不知道在哪一份，用 glob 找
lab_path = D / "labels" / img_path.parent.name / f"{name}.txt"
img = cv2.imread(str(img_path))
H, W = img.shape[:2]
for line in lab_path.read_text().splitlines():         # 一行一個框
    _, cx, cy, w, h = map(float, line.split())
    x1, y1 = int((cx - w / 2) * W), int((cy - h / 2) * H)  # 換回像素左上角
    x2, y2 = int((cx + w / 2) * W), int((cy + h / 2) * H)  # 右下角
    cv2.rectangle(img, (x1, y1), (x2, y2), (0, 0, 255), 2)  # 紅框（BGR）
    print("框（像素）：", x1, y1, x2, y2)
out = D / f"check_{name}.png"
cv2.imwrite(str(out), img)
print("寫到", out)
