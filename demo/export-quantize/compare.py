"""選修 E13：FP32 和 INT8 用「同一個門檻」比正確率，再在驗證集重選門檻。

先跑 export_int8.py 產生 out/model_fp32.bin、out/model_int8.bin。
資料全是 toy_model.py 用固定種子產生的「模擬」圖：
  驗證集 200 張（拿來選門檻）、測試集 24 張（只拿來報分數）。
在 repo 根目錄執行：
    python demo/export-quantize/compare.py
"""

import struct
from pathlib import Path

from toy_model import accuracy, make_images, score

OUT = Path("demo/export-quantize/out")

# 讀回兩個檔案
fp32 = list(struct.unpack("64f", (OUT / "model_fp32.bin").read_bytes()))
raw = (OUT / "model_int8.bin").read_bytes()
scale = struct.unpack("f", raw[:4])[0]           # 前 4 bytes 是 scale
q = struct.unpack("64b", raw[4:])                # 後 64 bytes 是整數
int8 = [v * scale for v in q]                    # 還原：整數 × scale

val_x, val_y = make_images(200, seed=1)          # 驗證集：選門檻用
test_x, test_y = make_images(24, seed=2)         # 測試集：只報分數


def best_threshold(weights):
    """在驗證集試 0.00～1.00，回傳答對最多的門檻。"""
    s = [score(weights, x) for x in val_x]
    ths = [i / 100 for i in range(101)]
    return max(ths, key=lambda t: accuracy(s, val_y, t))


for name, weights in [("fp32", fp32), ("int8", int8)]:
    size = (OUT / f"model_{name}.bin").stat().st_size
    s = [score(weights, x) for x in test_x]      # 測試集分數
    th = best_threshold(weights)                 # 重選的門檻
    print(f"{name}  size {size:3d} B"
          f" | 門檻 0.50 → {accuracy(s, test_y, 0.5)}/24"
          f" | 重選 {th:.2f} → {accuracy(s, test_y, th)}/24")
