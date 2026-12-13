"""選修 E10：產生「模擬」的測試圖（合成資料，不是 MVTec，也不用下載）。

產生 demo/yolo-service/samples/ 底下：
  scratch_test_008.png  有一道深色刮痕（明顯）
  scratch_test_013.png  有一道淡淡的刮痕（不明顯）
  good_test_002.png     沒有刮痕（良品）
  fake.png              其實是文字檔，只是副檔名取成 .png
  notes.txt             普通文字檔
固定亂數種子，每次產生的圖都一樣。需要 numpy、pillow。
在 repo 根目錄執行：
    python demo/yolo-service/make_images.py
"""

from pathlib import Path

import numpy as np
from PIL import Image

OUT = Path("demo/yolo-service/samples")
OUT.mkdir(parents=True, exist_ok=True)
rng = np.random.default_rng(10)                  # 固定種子 → 可重現


def base():
    # 320×240 灰色背景，加一點雜訊（像金屬表面）
    return 170 + rng.normal(0, 6, (240, 320))


def save(arr, name):
    img = Image.fromarray(arr.clip(0, 255).astype("uint8"), "L")
    img.save(OUT / name)
    print(name, (OUT / name).stat().st_size, "bytes")


a = base()
a[100:108, 60:250] -= 90                         # 深刮痕：x 60–249、y 100–107
save(a, "scratch_test_008.png")

b = base()
b[150:155, 180:290] -= 32                        # 淡刮痕：x 180–289、y 150–154
save(b, "scratch_test_013.png")

save(base(), "good_test_002.png")                # 沒有刮痕

(OUT / "fake.png").write_text("我不是圖片，只是名字叫 .png\n", encoding="utf-8")
(OUT / "notes.txt").write_text("今天的檢查筆記（合成文字）\n", encoding="utf-8")
print("fake.png、notes.txt 是文字檔")
