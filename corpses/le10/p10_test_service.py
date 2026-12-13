"""corpses/le10 的測試：測同資料夾的 yolo_service.py（壞的那支）。

這支本身沒壞，不用改。

TestClient 在同一個 Python 裡假裝送 HTTP 請求（不用開 port）。
三張有效圖要有 filename／conf／box／latency_ms；非圖片要回 400。
測試圖是 make_images.py 產生的「模擬」合成圖。
在 repo 根目錄執行：
    python corpses/le10/p10_test_service.py
"""

import sys
from pathlib import Path

from fastapi.testclient import TestClient

HERE = Path(__file__).parent
sys.path.insert(0, str(HERE))                    # 讓下一行找得到檔案
SAMPLES = HERE.parent.parent / "demo" / "yolo-service" / "samples"
from yolo_service import app  # noqa: E402

client = TestClient(app)
KEYS = {"filename", "conf", "box", "latency_ms"}   # 欄位契約

for name in ["scratch_test_008.png", "scratch_test_013.png",
             "good_test_002.png", "fake.png", "notes.txt"]:
    data = (SAMPLES / name).read_bytes()
    r = client.post("/detect", files={"file": (name, data)})
    body = r.json()
    if r.status_code == 200:
        ok = set(body) == KEYS                   # 欄位一個不多一個不少
        body.pop("latency_ms")                   # 每次不同，不印
        print("✓" if ok else "✗", r.status_code, body)
    else:
        print("✓" if r.status_code == 400 else "✗",
              r.status_code, body, "<-", name)
