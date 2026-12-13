"""選修 E02：把 MVTec 的瑕疵遮罩轉成 YOLO 的框標註，並寫出 data.yaml。

YOLO 要的是「每張圖一個 .txt，每塊瑕疵一行：類別 cx cy w h」，
座標都是 0～1 的相對值。正常品也要有 .txt，只是內容是空的。
先跑 make_fake_mvtec.py 和 split_dataset.py（E01）。
在 repo 根目錄執行：
    python demo/defect-inspection/mask_to_yolo.py
"""

import json
import shutil
from pathlib import Path

import cv2

ROOT = Path("demo/defect-inspection/fake_mvtec/bottle")
OUT = Path("demo/defect-inspection/yolo_data")    # YOLO 要的資料夾
split = json.loads((ROOT / "split.json").read_text())


def mask_to_lines(mask_path):
    """一張遮罩 → 幾行 YOLO 標註（一塊瑕疵一行）。"""
    mask = cv2.imread(str(mask_path), cv2.IMREAD_GRAYSCALE)  # 讀成黑白
    H, W = mask.shape
    contours, _ = cv2.findContours(mask, cv2.RETR_EXTERNAL,
                                   cv2.CHAIN_APPROX_SIMPLE)
    lines = []
    for c in contours:                             # 每一塊白色
        x, y, w, h = cv2.boundingRect(c)           # 像素框
        cx, cy = (x + w / 2) / W, (y + h / 2) / H  # 中心，0～1
        lines.append(f"0 {cx:.4f} {cy:.4f} {w / W:.4f} {h / H:.4f}")
    return lines


n_box = {}
for part, files in split.items():                  # train / val / test
    (OUT / "images" / part).mkdir(parents=True, exist_ok=True)
    (OUT / "labels" / part).mkdir(parents=True, exist_ok=True)
    n_box[part] = 0
    for f in map(Path, files):
        name = f"{f.parent.name}_{f.parts[-3]}_{f.stem}"   # scratch_test_003
        shutil.copy(f, OUT / "images" / part / f"{name}.png")
        lines = []
        if f.parent.name == "scratch":             # 正常品沒有遮罩
            lines = mask_to_lines(ROOT / "ground_truth/scratch" / f"{f.stem}_mask.png")
        (OUT / "labels" / part / f"{name}.txt").write_text("\n".join(lines))
        n_box[part] += len(lines)
        if name in ("scratch_test_003", "scratch_test_008", "good_test_003"):
            print(f"{name}.txt ->", " | ".join(lines) or "（空檔：正常品）")

(OUT / "data.yaml").write_text(
    f"path: {OUT.resolve()}\ntrain: images/train\nval: images/val\n"
    "test: images/test\nnames:\n  0: scratch\n")
print("框數：", n_box)
print("寫到", OUT / "data.yaml")
