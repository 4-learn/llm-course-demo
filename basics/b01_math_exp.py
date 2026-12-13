"""basics/b01_math_exp.py：最小範例。

新工具：import math、math.exp()、sum()
在 repo 根目錄執行：
    python basics/b01_math_exp.py
"""

import math  # 借用 Python 內建的數學工具箱

print("1.", math.exp(0))            # e 的 0 次方 = 1
print("2.", round(math.exp(1), 2))  # e 的 1 次方，約 2.72
print("3.", round(math.exp(2), 2))  # 分數大一點，結果大很多

nums = [1, 2, 3]
print("4.", sum(nums))              # 把 list 全部加起來 = 6
print("5.", [n / sum(nums) for n in nums])  # 各占幾成
