"""選修 E09：用 sklearn.calibration.calibration_curve 對答案。

和 calibration.py 讀同一份 live_records.json（文字模擬 VLM 的結果），
把自報信心度 0～100 換成 0～1，答對當 1、答錯當 0，再分 5 箱。
需要 scikit-learn（版本見 demo/defect-inspection/requirements.txt）。
在 repo 根目錄執行：
    python demo/vlm-confidence/calibration_sklearn.py
"""

import json

from sklearn.calibration import calibration_curve

with open("demo/vlm-confidence/live_records.json", encoding="utf-8") as f:
    records = [r for r in json.load(f) if r["confidence"] is not None]
y_true = [1 if r["correct"] else 0 for r in records]   # 答對 1、答錯 0
y_prob = [r["confidence"] / 100 for r in records]      # 95 → 0.95

# 分 5 箱（0～0.2、0.2～0.4…），空的箱子會被略過（照抄就好）
frac_right, mean_conf = calibration_curve(y_true, y_prob, n_bins=5)
for acc, conf in zip(frac_right, mean_conf):
    print(f"平均自報 {conf:.2f} -> 實際正確率 {acc:.2f}")
