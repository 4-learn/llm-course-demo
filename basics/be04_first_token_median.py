"""選修 E04 最小範例：perf_counter 量「第一個字」和「總共」，再取中位數。

fake_stream() 是模擬的串流：每一段文字隔一下才送到（time.sleep），
不連網、不呼叫模型。只用標準函式庫。在 repo 根目錄執行：
    python basics/be04_first_token_median.py
"""

import statistics
import time


def fake_stream(wait):                 # 模擬：模型一段一段吐字
    time.sleep(wait)                   # 第一段前要等比較久（想＋排隊）
    for piece in ["停機", "並通知", "值班"]:
        yield piece                    # yield：交出一段，下次從這裡繼續
        time.sleep(0.05)               # 之後每段很快


def measure(wait):
    start = time.perf_counter()        # 按下碼表
    first = None
    for piece in fake_stream(wait):
        if first is None:              # 第一段到了，記下來
            first = time.perf_counter() - start
    total = time.perf_counter() - start  # 全部收完
    return first, total


firsts = []
for wait in [0.2, 0.3, 1.5]:           # 第 3 次故意卡住
    first, total = measure(wait)
    firsts.append(first)
    print(f"第一個字 {first:.2f} s  總共 {total:.2f} s")

print("平均  ", round(statistics.mean(firsts), 2))
print("中位數", round(statistics.median(firsts), 2))
