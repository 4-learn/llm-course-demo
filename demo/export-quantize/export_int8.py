"""選修 E13：把「模擬」小模型匯出成 FP32 和 INT8 兩個檔案，比大小。

真實課堂（老師示範，這台機器沒實測）：
    model.export(format="openvino", int8=True)
這裡用純 Python 做同一件事的縮小版：
  FP32：每個權重存成 4 bytes 的 float
  INT8：先算 scale = 最大絕對值 / 127，每個權重 round(w / scale)，存成 1 byte
在 repo 根目錄執行：
    python demo/export-quantize/export_int8.py
"""

import struct
from pathlib import Path

from toy_model import make_weights

OUT = Path("demo/export-quantize/out")
OUT.mkdir(exist_ok=True)

weights = make_weights()                          # 64 個 float
fp32 = OUT / "model_fp32.bin"
fp32.write_bytes(struct.pack("64f", *weights))    # 64 個 × 4 bytes

scale = max(abs(w) for w in weights) / 127        # 一格代表多少
q = [round(w / scale) for w in weights]           # 變成 -127～127 的整數
int8 = OUT / "model_int8.bin"
int8.write_bytes(struct.pack("f", scale) + struct.pack("64b", *q))

print(f"scale = {scale:.4f}（一格 = {scale:.4f}）")
print("前 4 個權重 FP32：", [round(w, 3) for w in weights[:4]])
print("前 4 個權重 INT8：", q[:4])
print("INT8 還原回來：  ", [round(v * scale, 3) for v in q[:4]])
print("INT8 裡出現的整數：", sorted(set(q)))
print(f"{fp32.name}: {fp32.stat().st_size} bytes")
print(f"{int8.name}: {int8.stat().st_size} bytes"
      f"（scale 4 + 權重 64）")
