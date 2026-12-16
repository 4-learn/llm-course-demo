"""選修 E18 最小範例：threading.Event 像一個「門鈴燈」。

set() 按門鈴（燈亮）、clear() 重設（燈滅）、
wait(timeout=秒) 最多等幾秒：等到燈亮回 True，等不到回 False。
只用標準函式庫。在 repo 根目錄執行：
    python basics/be18_event_wait.py
"""

import threading, time

bell = threading.Event()   # 門鈴燈，一開始滅
print("1.", bell.is_set())           # False
print("2.", bell.wait(timeout=0.2))  # 等不到

bell.set()                 # 按門鈴（燈亮）
print("3.", bell.wait(timeout=0.2))  # 馬上 True
bell.clear()               # 重設（燈滅）
print("4.", bell.is_set())           # False

# 0.3 秒後「別人」按門鈴（照抄就好）
threading.Timer(0.3, bell.set).start()
t0 = time.monotonic()      # 開始計時
ok = bell.wait(timeout=2.0)          # 最多等 2 秒
print("5.", ok, f"等了 {time.monotonic()-t0:.1f} 秒")
