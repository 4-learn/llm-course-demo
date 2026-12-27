"""假的 ESP32-CAM：沒有板子也能做作業。

模擬 ESP32 上的小網頁服務：
    GET /capture?size=small|large   需要 header  X-API-Key
回應：一張 JPEG（固定的 homework/assets/sample.jpg）
    金鑰不對 → 401；size 不是 small／large → 422
在 repo 根目錄開（建議用 tmux 開著）：
    python -m uvicorn --app-dir homework fake_esp32:app --port 8032
需要 fastapi、uvicorn（第 19 講裝過；沒有就 pip install "fastapi==0.128.0" "uvicorn==0.40.0"）
"""
from pathlib import Path

from fastapi import FastAPI, Header
from fastapi.responses import JSONResponse, Response

KEY = "esp32-demo-key"            # 假板子的金鑰；真板子請換成自己的
PHOTO = Path(__file__).parent / "assets" / "sample.jpg"
app = FastAPI(title="假的 ESP32-CAM")


@app.get("/capture")
def capture(size: str = "small", x_api_key: str = Header(default="")):
    if x_api_key != KEY:
        return JSONResponse(status_code=401, content={"ok": False, "error": "bad_key"})
    if size not in ("small", "large"):
        return JSONResponse(status_code=422, content={"ok": False, "error": "bad_size"})
    return Response(content=PHOTO.read_bytes(), media_type="image/jpeg")
