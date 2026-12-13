"""選修 E12 最小範例：time.perf_counter_ns 打點、換算毫秒、JPEG bytes、None。

不需要相機和網路：讀 demo/capture-latency/frame.jpg（合成圖）。
在 repo 根目錄執行：
    python basics/be12_perf_counter_ns.py
第 1、2、3 行的數字每次都不同。
"""

import time

t0 = time.perf_counter_ns()       # 1. 碼表按一下：很大的整數（奈秒）
print("1.", t0)                   #    起點不固定，單看沒意義
time.sleep(0.25)                  # 2. 做一件事：睡 0.25 秒
t1 = time.perf_counter_ns()       #    再按一下
print("2.", t1 - t0, "ns")        #    相減才是經過的時間
print("3.", (t1 - t0) // 1_000_000, "ms")  # 3. 奈秒 → 毫秒

# 4. 相機給的 JPEG 就是一串 bytes，開頭固定是 ff d8
with open("demo/capture-latency/frame.jpg", "rb") as f:
    data = f.read()
print("4.", len(data), "bytes，開頭", data[:2])

vlm_ms = None                     # 5. 沒跑就記 None，不寫 0
print("5. vlm", "未呼叫" if vlm_ms is None else f"{vlm_ms} ms")
