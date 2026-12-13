"""選修 E13 最小範例：Counter 數件數、re.findall 挑出文字裡的數字。

Counter：像點名簿，每看到一次就 +1；most_common() 由多到少排好。
re.findall：從一段文字裡，把「長得像數字」的片段全部挑出來。
資料是手打的 6 筆（模擬）。只用標準函式庫。在 repo 根目錄執行：
    python basics/be13_counter_findall.py
"""

import re
from collections import Counter

kinds = ["scratch", "stain", "scratch", "dent", "scratch", "stain"]
tally = Counter(kinds)                 # 一次數完
print("1.", tally)
print("2.", tally.most_common(1))      # 最多的那一個：[(名稱, 次數)]
print("3.", tally["lens_blocked"])     # 沒出現過 → 0

reply = "刮痕 3 件最多，比上週多 25%，夜班 0.5 小時巡一次"
nums = re.findall(r"\d+(?:\.\d+)?", reply)   # 數字，可帶小數點
print("4.", nums)                      # 挑出來的是字串
allowed = {str(n) for n in tally.values()}   # 統計表裡有的數
print("5.", [n for n in nums if n not in allowed])   # 查不到的
