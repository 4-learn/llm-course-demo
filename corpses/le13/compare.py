"""這具壞了：corpses/le13/compare.py

只壞一個地方。修好後輸出要和
demo/export-quantize/compare.py 一模一樣。

原本用途：FP32 和 INT8 用同一個門檻比正確率，再在驗證集重選門檻。
資料全是 toy_model.py 產生的「模擬」圖。
先跑 python demo/export-quantize/export_int8.py，再在 repo 根目錄執行：
    python corpses/le13/compare.py
"""

import struct
import sys
from pathlib import Path

sys.path.insert(0, "demo/export-quantize")      # 借用 demo 的 toy_model.py

from toy_model import accuracy, make_images, score

OUT = Path("demo/export-quantize/out")

# 讀回兩個檔案
fp32 = list(struct.unpack("64f", (OUT / "model_fp32.bin").read_bytes()))
raw = (OUT / "model_int8.bin").read_bytes()
scale = struct.unpack("f", raw[:4])[0]           # 前 4 bytes 是 scale
q = struct.unpack("64b", raw[4:])                # 後 64 bytes 是整數
int8 = [v for v in q]                            # 還原回小數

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
