"""corpses/le07（壞掉的版本，只壞一個地方）：讀 run_both.py 存的 records.json，算兩個模型的正確率、延遲、unknown（離線）。

同一組 16 張圖、同一份答案，兩邊公平比。unknown 也算進分母（算答錯），
不能把「無法判定」的圖偷偷拿掉。VLM 那一半是模擬（文字替身，不是圖片）。
需要 scikit-learn。在 repo 根目錄執行：
    python demo/model-compare/compare.py
"""

import json
from pathlib import Path

from sklearn.metrics import classification_report

records = json.loads(Path("demo/model-compare/records.json").read_text())
truth = [r["truth"] for r in records]                 # 正確答案，一張一格

for name in ["yolo", "vlm"]:
    pred = [r[name] for r in records]                 # 這個模型的答案
    right = sum(t == p for t, p in zip(truth, pred))  # 答對幾張
    unknown = pred.count("unknown")                   # 無法判定幾張
    ms = [r[name + "_ms"] for r in records]
    avg = sum(ms) / len(ms)                           # 平均延遲
    print(f"== {name:4}: accuracy {right}/{len(records) - unknown}  "
          f"avg_latency {avg:.1f} ms  unknown={unknown}")
    print(classification_report(truth, pred, labels=["yes", "no"],
                                zero_division=0, digits=2))
