"""選修 E08：用 sklearn.metrics.precision_recall_curve 對答案。

和 threshold.py 用同一份「模擬」分數 val_scores.csv，
確認自己寫的 precision／recall 和 sklearn 算的一樣。
需要 scikit-learn（版本見 demo/defect-inspection/requirements.txt）。
在 repo 根目錄執行：
    python demo/cascade-threshold/pr_curve_sklearn.py
"""

import csv

from sklearn.metrics import precision_recall_curve

with open("demo/cascade-threshold/val_scores.csv", encoding="utf-8") as f:
    rows = list(csv.DictReader(f))
labels = [int(r["label"]) for r in rows]
scores = [float(r["score"]) for r in rows]

# 一次算出「每個可能門檻」的 precision、recall（照抄就好）
precision, recall, thresholds = precision_recall_curve(labels, scores)
print("sklearn 試了", len(thresholds), "個門檻")
for p, r, t in zip(precision, recall, thresholds):
    if t in (0.31, 0.39, 0.68):                  # 只印我們關心的三個
        print(f"門檻 {t:.2f}: precision {p:.2f}, recall {r:.2f}")
