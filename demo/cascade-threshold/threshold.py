"""選修 E07：依需求「漏檢不能超過 X%」，在驗證集上選 LOW、HIGH 兩個門檻。

級聯的規則（E09 會真的串起來）：
    score <  LOW          → 直接判良品（放行）
    LOW <= score < HIGH   → 拿不準，送 VLM 再看
    score >= HIGH         → 直接判瑕疵
資料是 make_scores.py 產生的「模擬」分數，不是真的 YOLO 輸出。
只用標準函式庫。在 repo 根目錄執行：
    python demo/cascade-threshold/threshold.py          # 漏檢 ≤ 5%
    python demo/cascade-threshold/threshold.py 0.01     # Workshop：漏檢 ≤ 1%
"""

import csv
import sys

MAX_MISS = float(sys.argv[1]) if len(sys.argv) > 1 else 0.05  # 漏檢上限
MIN_PRECISION = 0.98        # HIGH 以上直接判瑕疵：要 98% 都真的是瑕疵

with open("demo/cascade-threshold/val_scores.csv", encoding="utf-8") as f:
    rows = list(csv.DictReader(f))                  # 每列變成一個 dict
labels = [int(r["label"]) for r in rows]            # 1＝瑕疵、0＝良品
scores = [float(r["score"]) for r in rows]          # 模擬的 YOLO 分數


def rates(th):
    """門檻 th：分數 >= th 算「抓到」，回傳 (precision, recall)。"""
    tp = sum(1 for y, s in zip(labels, scores) if s >= th and y == 1)
    fp = sum(1 for y, s in zip(labels, scores) if s >= th and y == 0)
    fn = sum(1 for y, s in zip(labels, scores) if s < th and y == 1)
    precision = tp / (tp + fp) if tp + fp > 0 else 1.0
    return precision, tp / (tp + fn)


ths = [i / 100 for i in range(101)]                 # 0.00, 0.01, …, 1.00
ok_low = [t for t in ths if rates(t)[1] >= 1 - MAX_MISS]
ok_high = [t for t in ths if rates(t)[0] >= MIN_PRECISION]
if not ok_low or not ok_high:
    print("沒有可行門檻：這個需求在這份驗證集上做不到")
    sys.exit(1)

low = max(ok_low)               # 還守得住漏檢上限的「最高」門檻
high = max(min(ok_high), low)   # 夠準的「最低」門檻；不能低於 LOW
p, r = rates(low)
middle = sum(1 for s in scores if low <= s < high)  # 要送 VLM 的張數

print(f"需求：漏檢 ≤ {MAX_MISS:.0%}（recall ≥ {1 - MAX_MISS:.0%}），"
      f"驗證集 {len(rows)} 張（模擬）")
print(f"LOW  threshold: {low:.2f}  (precision {p:.2f}, recall {r:.2f})")
print(f"HIGH threshold: {high:.2f}  (precision {rates(high)[0]:.2f})")
print(f"介於兩者之間、要送 VLM 的比例：{middle / len(rows):.1%}"
      f"（{middle} 張）")
