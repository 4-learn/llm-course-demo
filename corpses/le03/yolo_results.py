"""這具壞了：corpses/le03/yolo_results.py

只壞一個地方。修好後輸出要和
demo/defect-inspection/yolo_results.py 一模一樣。

原本用途：用 teacher.pt 對 6 張模擬測試圖推論，印出每張「最高分」的偵測。
先跑 make_fake_mvtec.py、split_dataset.py、mask_to_yolo.py、train_teacher_weights.py。
在 repo 根目錄執行：
    python corpses/le03/yolo_results.py
"""

import sys
from pathlib import Path

from ultralytics import YOLO

D = Path("demo/defect-inspection")
CONF = float(sys.argv[1]) if len(sys.argv) > 1 else 0.01   # 門檻：低於它的框不要
NAMES = ["good_test_002", "good_test_014", "good_train_005",
         "scratch_test_017", "scratch_test_020", "scratch_test_023"]

model = YOLO(D / "teacher.pt")                            # 載入教師權重
print(f"門檻 conf={CONF}")
for name in NAMES:
    img = D / "yolo_data/images/test" / f"{name}.png"
    r = model(img, conf=CONF, verbose=False)[0]           # 一張圖 → 一份結果
    confs = r.boxes.conf.tolist()                         # 每個框的信心度
    if len(confs) == 0:                                   # 一個框都沒有
        print(f"{name}.png  沒有偵測")
        continue
    best = confs.index(min(confs))                        # 最高分在第幾格
    cls = int(r.boxes.cls[best])                          # 同一格的類別編號
    box = [round(v) for v in r.boxes.xyxy[best].tolist()]  # 同一格的框（像素）
    print(f"{name}.png  {r.names[cls]} conf={confs[best]:.2f} "
          f"box={tuple(box)}  共 {len(confs)} 框")
