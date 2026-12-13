"""選修 E12 workshop：讀 20 張的打點紀錄，算每一段的平均，找出最慢的一段。

讀 demo/capture-latency/timings.csv（capture_latency.py 實跑一次存下的紀錄，
延遲全是模擬）。vlm_ms 空白＝那張沒呼叫 VLM，不能當 0 算。
在 repo 根目錄執行：
    python demo/capture-latency/summarize.py
想用自己剛跑的紀錄：python demo/capture-latency/summarize.py timings_new.csv
"""

import csv
import sys

name = sys.argv[1] if len(sys.argv) > 1 else "timings.csv"
with open("demo/capture-latency/" + name, encoding="utf-8") as f:
    rows = list(csv.DictReader(f))                 # 每列一張圖


def column(key):
    """取出一欄的數字；空白（沒呼叫）跳過。"""
    return [int(r[key]) for r in rows if r[key] != ""]


avg = {}
for key, label in [("capture_ms", "capture+network"),
                   ("yolo_ms", "yolo"), ("vlm_ms", "vlm")]:
    values = column(key)
    avg[label] = sum(values) / len(values)         # 只除以「有跑」的張數
    print(f"{label:16} 平均 {avg[label]:6.0f} ms"
          f"（{len(values):2d} 張，最慢 {max(values)} ms）")

slowest = max(avg, key=avg.get)                    # 平均最大的那一段
print("最慢的一段：", slowest)
total = sum(column("capture_ms")) + sum(column("yolo_ms")) \
    + sum(column("vlm_ms"))
print(f"20 張總共 {total / 1000:.1f} 秒，平均每張 {total / len(rows):.0f} ms")
