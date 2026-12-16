"""壞掉的練習（選修 E04 workshop）：只壞一個地方，修好後輸出要和 demo 版一樣。

原本：同一個（模擬的）串流量 5 次，第一個字和總共各取中位數。

模擬串流：第一段前等 wait 秒（像模型在想、在排隊），之後每段隔 0.05 秒。
不連網、不呼叫模型，數字是 time.sleep 設定出來的（模擬），
用來確認碼表寫對；真的雲端／地端要用 measure.py。
只用標準函式庫。在 repo 根目錄執行：
    python corpses/le04/stopwatch.py
"""

import statistics
import time

WAITS = [0.40, 0.50, 2.00, 0.45, 0.50]   # 第 3 次故意卡住（模擬）
PIECES = ["停機並通知值班", "｜", "溫度", "超限"]


def fake_stream(wait):
    time.sleep(wait)                     # 第一段前要等
    for piece in PIECES:
        yield piece                      # 交出一段
        time.sleep(0.05)                 # 之後每段很快


def measure(wait):
    first, text = None, ""
    for piece in fake_stream(wait):
        start = time.perf_counter()      # 碼表在送出前按下
        if first is None:                # 第一段到了
            first = time.perf_counter() - start
        text += piece
    total = time.perf_counter() - start  # 全部收完
    return first, total, text


firsts, totals = [], []
for i, wait in enumerate(WAITS, start=1):
    first, total, text = measure(wait)
    firsts.append(first)
    totals.append(total)
    print(f"第 {i} 次  第一個字 {first:.2f} s  總共 {total:.2f} s  {text}")
print(f"平均    第一個字 {statistics.mean(firsts):.2f} s"
      f"  總共 {statistics.mean(totals):.2f} s")
print(f"中位數  第一個字 {statistics.median(firsts):.2f} s"
      f"  總共 {statistics.median(totals):.2f} s")
