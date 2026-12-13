"""選修 E12：抓圖 → YOLO → (低信心才) VLM，三段各花幾毫秒，用量的。

這台機器沒有 ESP32-CAM、沒有 YOLO 權重、沒有 VLM，所以：
  擷取＋傳輸：真的發 HTTP 去抓 JPEG，但對象是本機假相機 fake_cam.py（延遲是模擬）
  YOLO、VLM：用 time.sleep 模擬花的時間，conf 是寫死的模擬分數
只有「打點、相減、換算毫秒、存檔」是真的。換成真硬體時，只要換掉三個函式。
結果另存 demo/capture-latency/timings_new.csv（不會蓋掉課堂用的 timings.csv）。
在 repo 根目錄執行（約 15 秒）：
    python demo/capture-latency/capture_latency.py
毫秒數每次可能差幾毫秒。
"""

import csv
import random
import sys
import time
from urllib.request import urlopen

sys.path.insert(0, "demo/capture-latency")
from fake_cam import start  # noqa: E402

LOW, HIGH = 0.39, 0.68                 # E08 選的兩條線：中間才送 VLM
CONFS = [0.91, 0.12, 0.55, 0.08, 0.77, 0.15, 0.44, 0.83, 0.05, 0.22,
         0.61, 0.10, 0.88, 0.35, 0.48, 0.95, 0.18, 0.72, 0.52, 0.09]
rng = random.Random(7)                 # 模擬用的亂數，固定種子


def capture(base):
    with urlopen(base + "/capture", timeout=3) as r:  # 最多等 3 秒
        return r.read()                # JPEG 的原始 bytes


def yolo(jpeg, i):
    time.sleep(rng.randint(28, 45) / 1000)   # 模擬 YOLO 推論時間
    return CONFS[i]                          # 模擬分數


def vlm(jpeg):
    time.sleep(rng.randint(1500, 2300) / 1000)  # 模擬 VLM 回覆時間
    return "yes"


def ms(t_start, t_end):
    return (t_end - t_start) // 1_000_000    # 奈秒 → 毫秒


base = start()
rows = []
for i in range(20):
    t0 = time.perf_counter_ns()              # 打點 0：要抓圖前
    jpeg = capture(base)
    t1 = time.perf_counter_ns()              # 打點 1：圖到手
    conf = yolo(jpeg, i)
    t2 = time.perf_counter_ns()              # 打點 2：YOLO 算完
    vlm_ms = None                            # None＝沒呼叫
    if LOW <= conf < HIGH:                   # 拿不準才問 VLM
        vlm(jpeg)
        vlm_ms = ms(t2, time.perf_counter_ns())  # 打點 3
    rows.append([i + 1, len(jpeg), ms(t0, t1), ms(t1, t2), vlm_ms, conf])
    shown = "未呼叫" if vlm_ms is None else f"{vlm_ms:4d} ms"
    print(f"{i + 1:2d} capture+network {ms(t0, t1):4d} ms | "
          f"yolo {ms(t1, t2):3d} ms | vlm {shown} | conf {conf:.2f}")

with open("demo/capture-latency/timings_new.csv", "w",
          newline="", encoding="utf-8") as f:
    w = csv.writer(f)
    w.writerow(["frame", "jpeg_bytes", "capture_ms", "yolo_ms",
                "vlm_ms", "conf"])
    w.writerows(rows)                        # None 寫進 CSV 變成空格
print("存到 demo/capture-latency/timings_new.csv")
