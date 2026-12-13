"""這具壞了：corpses/le05/encode_images.py

只壞一個地方。修好後輸出要和
demo/vlm-json-check/encode_images.py 一模一樣。

原本用途：把 6 張測試圖轉成 data URL，組成 VLM 的 image_url 訊息，
再模仿伺服器拆開、解碼，確認和原圖相同（離線，不需要 .env）。
先跑 E01 的 make_fake_mvtec.py。
在 repo 根目錄執行：
    python corpses/le05/encode_images.py
"""

import base64
import json
from pathlib import Path

TEST = Path("demo/defect-inspection/fake_mvtec/bottle/test")
PICKS = ["good/003", "good/007", "good/011",
         "scratch/002", "scratch/008", "scratch/015"]


def to_data_url(path):
    raw = path.read_bytes()                       # 圖檔 → 位元組
    b64 = base64.b64encode(raw).decode()          # 位元組 → 文字
    return "data:image/jpeg;base64," + b64        # 加上檔案類型


def server_check(url, path):
    """模仿伺服器：拆開 data URL，解碼後要和原圖一模一樣。"""
    header, data = url.split(",", 1)              # 逗號前是標頭
    if header != "data:image/png;base64":
        return False
    return base64.b64decode(data) == path.read_bytes()


total = 0
for pick in PICKS:
    path = TEST / f"{pick}.png"
    url = to_data_url(path)
    msg = {"role": "user", "content": [
        {"type": "text", "text": "有沒有瑕疵？只回 JSON。"},
        {"type": "image_url", "image_url": {"url": url}}]}
    size = len(json.dumps(msg))                   # 這則訊息有多長
    total += size
    name = pick.replace("/", "_test_") + ".png"   # good_test_003.png
    mark = "✓" if server_check(url, path) else "✗"
    print(f"{mark} {name:21} {path.stat().st_size:6} 位元組"
          f" → {len(url):6} 字  {url[:30]}…")
print(f"6 則訊息共 {total} 字（約 {total / 1024:.0f} KB）")
