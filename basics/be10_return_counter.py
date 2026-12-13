"""選修 E10 最小範例：early return（提早回傳）和 collections.Counter（計數器）。

early return：函式一遇到 return 就結束，後面的行不會跑。
Counter：像 dict，但沒出現過的鍵直接當 0，適合「數幾次」。
分數是「模擬」的。只用標準函式庫。在 repo 根目錄執行：
    python basics/be10_return_counter.py
"""

from collections import Counter


def grade(conf):
    if conf >= 0.68:
        return "yes"      # 到這裡就結束，下面不會跑
    if conf < 0.39:
        return "no"
    return "ask_vlm"      # 前兩個都沒中，才走到這行


for conf in [0.92, 0.68, 0.50, 0.39, 0.10]:
    print(conf, "→", grade(conf))

tally = Counter()                     # 空的計數器
for conf in [0.92, 0.50, 0.10, 0.45]:
    tally[grade(conf)] += 1           # 沒出現過的鍵從 0 開始加
print(tally)
print("送人工：", tally["human"])     # 沒出現過 → 0，不會出錯
