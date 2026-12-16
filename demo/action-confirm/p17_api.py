"""選修 E17：把待確認佇列包成 FastAPI，/confirm/{pid} 用路徑參數。

不開伺服器：TestClient 在同一個 Python 裡假裝送 HTTP 請求。
LED 是模擬的（沿用 p17_whitelist.py），沒有接 ESP32-CAM。
需要 fastapi、httpx。在 repo 根目錄執行：
    python demo/action-confirm/p17_api.py
"""

import sys
from pathlib import Path

from fastapi import FastAPI, HTTPException
from fastapi.testclient import TestClient

sys.path.insert(0, str(Path(__file__).parent))   # 找得到同資料夾
from p17_whitelist import LED, PENDING, confirm, propose  # noqa: E402

app = FastAPI()


@app.post("/propose/{text}")           # 模型的提議放在網址裡
def api_propose(text: str):
    return {"result": propose(text)}


@app.post("/confirm/{pid}")            # {pid}：網址這一段當參數
def api_confirm(pid: str):
    result = confirm(pid)
    if result == 404:                  # 沒有或用過 → HTTP 404
        raise HTTPException(404, f"{pid} 不在待確認佇列")
    return result


if __name__ == "__main__":
    client = TestClient(app)
    for url in ["/propose/led_on", "/propose/delete_all",
                "/confirm/a00001", "/confirm/a00001",
                "/confirm/zzz"]:
        r = client.post(url)
        print(r.status_code, url, "->", r.json())
    print("LED:", LED, "| 佇列:", PENDING)
