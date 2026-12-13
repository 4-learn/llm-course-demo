"""選修 E06 最小範例：time.perf_counter 量時間、classification_report 算分數。

6 張圖的答案和預測都是「模擬」的（手寫），其中一張預測是 unknown。
需要 scikit-learn（demo/defect-inspection/requirements.txt）。
在 repo 根目錄執行：
    python basics/be06_timer_report.py
"""

import time

from sklearn.metrics import classification_report

# 1. perf_counter：碼表，前後各按一次，相減就是經過的秒數
t0 = time.perf_counter()
total = sum(range(1_000_000))            # 隨便做點事
ms = (time.perf_counter() - t0) * 1000   # 秒 × 1000 = 毫秒
print(f"1. 花了 {ms:.1f} ms（每次可能不同）")

# 2. 答案和預測，一張圖一格，順序要對齊
truth = ["yes", "yes", "yes", "no", "no", "no"]
pred = ["yes", "unknown", "no", "no", "no", "yes"]

# 3. 答對幾張：unknown 也算一張，算錯
right = sum(t == p for t, p in zip(truth, pred))
print(f"2. accuracy {right}/{len(truth)}")

# 4. 只看 yes／no 兩類，算 precision、recall（照抄就好）
print(classification_report(truth, pred, labels=["yes", "no"],
                            zero_division=0, digits=2))
