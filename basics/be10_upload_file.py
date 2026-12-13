"""選修 E10 最小範例：FastAPI 收上傳檔案（UploadFile）、讀成 bytes、不合格回 400。

不開伺服器：用 TestClient 在同一支程式裡假裝送 HTTP 請求。不會連網。
需要 fastapi、python-multipart、httpx（TestClient 會用到）。
在 repo 根目錄執行：
    python basics/be10_upload_file.py
"""

from fastapi import FastAPI, HTTPException, UploadFile
from fastapi.testclient import TestClient

app = FastAPI()


@app.post("/size")
async def size(file: UploadFile):   # 上傳欄位也要叫 file
    data = await file.read()        # 等讀完，拿到 bytes
    if len(data) == 0:
        raise HTTPException(400, "空檔案")  # 回 400
    return {"name": file.filename, "bytes": len(data)}


client = TestClient(app)            # 假的 curl
r = client.post("/size", files={"file": ("a.txt", b"hello")})
print("1.", r.status_code, r.json())
r = client.post("/size", files={"file": ("b.txt", b"")})
print("2.", r.status_code, r.json())
r = client.post("/size", files={"photo": ("c.txt", b"hi")})
print("3.", r.status_code, r.json()["detail"][0]["msg"])
