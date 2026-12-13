"""選修 E03 教師備課用：用 E02 的 yolo_data 訓練一個小 YOLO，存成 teacher.pt。

學生不用跑這支（上課直接拿 teacher.pt）。只有 CPU 也能跑，約幾分鐘。
第一次執行會自動下載 yolov8n.pt（約 6 MB，官方預訓練權重）。
先跑 make_fake_mvtec.py、split_dataset.py、mask_to_yolo.py。
在 repo 根目錄執行：
    python demo/defect-inspection/train_teacher_weights.py
"""

import shutil
from pathlib import Path

from ultralytics import YOLO

HERE = Path("demo/defect-inspection")
model = YOLO("yolov8n.pt")                       # 從官方的小模型開始微調
model.train(data=str(HERE / "yolo_data/data.yaml"), epochs=30, imgsz=256,
            batch=16, device="cpu", seed=0, deterministic=True,
            project=str(HERE.resolve() / "runs"), name="teacher", exist_ok=True,
            plots=False, verbose=False)
best = HERE / "runs/teacher/weights/best.pt"
shutil.copy(best, HERE / "teacher.pt")
print("寫到", HERE / "teacher.pt")
