"""選修 E17 最小範例：deque(maxlen=N) 只記得最近 N 個。

像只貼得下 3 張便利貼的小白板：貼第 4 張，最舊那張自動掉下去。
只用標準函式庫。在 repo 根目錄執行：
    python basics/be17_deque_maxlen.py
"""

from collections import deque

window = deque(maxlen=3)        # 最多 3 個，滿了擠掉最舊的
for x in [True, False, True, True, True]:
    window.append(x)            # 新的放右邊
    full = len(window) == 3     # 滿了嗎？
    print(list(window), "滿" if full else "未滿",
          "全真" if all(window) else "")

print("all([]) =", all([]))     # 空的也算「全部為真」！
print("all('..') =", all(".."))  # 非空字元都算真
