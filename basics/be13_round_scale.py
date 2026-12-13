"""選修 E13 最小範例：把小數「量化」成 -127～127 的整數，再還原。

量化 = 用 1 byte 的整數，近似原本 4 bytes 的小數。
做法：scale = 最大絕對值 / 127；整數 = round(小數 / scale)。
在 repo 根目錄執行：
    python basics/be13_round_scale.py
"""

import struct

weights = [0.12, -0.5, 0.33, 0.01]        # 四個 float 權重

scale = max(abs(w) for w in weights) / 127  # 一格多大
q = [round(w / scale) for w in weights]     # 四捨五入
back = [v * scale for v in q]               # 乘回去 = 還原

print("1. scale:", round(scale, 5))
print("2. 整數:", q)
print("3. 還原:", [round(b, 4) for b in back])
err = [b - w for w, b in zip(weights, back)]  # 還原 − 原本
print("4. 誤差:", [round(e, 4) for e in err])
# struct.pack 把數字變 bytes："f" 小數、"b" 整數
print("5. bytes:", len(struct.pack("4f", *weights)),
      "→", len(struct.pack("4b", *q)))
