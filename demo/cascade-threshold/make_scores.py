"""選修 E08：產生「模擬」的驗證集分數 val_scores.csv（教師備課用）。

不是真的 YOLO 輸出：用固定亂數種子，模擬 1000 張驗證圖的
「YOLO 最高分 conf」——200 張有瑕疵（label=1）、800 張良品（label=0）。
瑕疵圖的分數大多偏高、良品大多偏低，但兩邊會重疊，跟真的模型一樣。
在 repo 根目錄執行：
    python demo/cascade-threshold/make_scores.py
"""

import csv
import random
from pathlib import Path

OUT = Path("demo/cascade-threshold/val_scores.csv")
rng = random.Random(7)                       # 固定種子：每次產生一樣的資料

rows = []
for i in range(1000):
    label = 1 if i < 200 else 0              # 前 200 張是瑕疵
    if label == 1:
        score = rng.betavariate(5, 2)        # 瑕疵：分數集中在 0.7 左右
    else:
        score = rng.betavariate(1.3, 6)      # 良品：分數集中在 0.15 左右
    rows.append({"image_id": f"val_{i:04d}", "label": label,
                 "score": f"{score:.2f}"})

with OUT.open("w", newline="", encoding="utf-8") as f:
    w = csv.DictWriter(f, fieldnames=["image_id", "label", "score"])
    w.writeheader()
    w.writerows(rows)
print(f"寫出 {OUT}：{len(rows)} 張（瑕疵 200、良品 800，模擬）")
