"""第 19 講：把 order_api.py 的 get_order() 真的開成 FastAPI 服務。

契約和 order_api.py 一模一樣（422 格式錯、404 查無或無權、200 成功），
只是這次用網址呼叫。Langflow 的 API Request 節點也呼叫這個網址。

安裝（與課程 requirements.txt 分開）：
    pip install "fastapi==0.128.0" "uvicorn==0.40.0"
在 repo 根目錄啟動：
    python -m uvicorn --app-dir demo/safe-tool order_service:app --port 8018
測試：
    curl "http://127.0.0.1:8018/orders/ORD-1001?user=U01"
"""
from fastapi import FastAPI
from fastapi.responses import JSONResponse

from order_api import get_order  # 同一個函式，不重寫一次

app = FastAPI(title="合成訂單查詢")


@app.get("/orders/{order_id}")
def read_order(order_id: str, user: str):
    code, body = get_order(user, order_id)  # 檢查格式 → 權限 → 查資料
    return JSONResponse(status_code=code, content=body)
