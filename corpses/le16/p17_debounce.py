"""選修 E16 workshop（只壞一個地方）：去抖動——連續 N 張都偵測到，才算一個事件。

影格是手打字串（模擬）：Y = 偵測到、. = 沒偵測到。
沒有相機、沒有模型；只用標準函式庫。在 repo 根目錄執行：
    python corpses/le16/p17_debounce.py
"""

from collections import deque

FRAMES = "..Y....YYY..YY.YYYY"     # 講義範例序列（模擬）


class Debouncer:
    def __init__(self, n):
        self.n = n
        self.window = deque()          # 只記最近 n 張

    def update(self, hit):
        self.window.append(hit)        # 新的一張放進來
        full = len(self.window) == self.n   # 滿了嗎？
        return full and all(self.window)    # 滿且全真


for n in [2, 3, 5]:
    d = Debouncer(n)
    events = [d.update(c == "Y") for c in FRAMES]  # 逐張餵
    marks = "".join("!" if e else " " for e in events)
    where = [i for i, e in enumerate(events) if e]  # 第幾張
    print(f"N={n} frames: {FRAMES}")
    print(f"    events: {marks.rstrip()}")
    print(f"    觸發在第 {where} 張，共 {len(where)} 次")
