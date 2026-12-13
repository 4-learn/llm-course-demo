"""向外部服務要活動資料：每種失敗都有明確出口。

規則：
  等待有上限（timeout=1 秒）；
  HTTP 錯誤、連不上、逾時，各回一個明確的 status；
  200 也要檢查欄位，缺欄位不算成功；
  回應內容只是資料，不會被當成指令執行。
外部服務用 fake_service.py 在本機模擬（假回應、可重播），
不需要網路。在 repo 根目錄執行：
    python demo/http-get/fetch_event.py
"""

import json
import time
from urllib.error import HTTPError, URLError
from urllib.request import urlopen

from fake_service import start

NEED = ("name", "date")  # 下游模板要用的欄位


def fetch(url, timeout=1):
    try:
        with urlopen(url, timeout=timeout) as r:  # 最多等
            data = json.loads(r.read())  # 文字 → dict
    except HTTPError as e:     # 有回應，但不是 2xx
        return {"status": "http_error", "code": e.code}
    except URLError:           # 根本連不上
        return {"status": "unreachable"}
    except TimeoutError:       # 等太久
        return {"status": "timeout"}
    missing = [k for k in NEED if k not in data]
    if missing:                # 200 但缺欄位
        return {"status": "bad_format", "missing": missing}
    return {"status": "ok", "data": data}


base = start()  # 開本機假服務
paths = ["/event/ok", "/event/missing", "/event/down",
         "/event/slow", "/event/inject"]
for p in paths:
    t0 = time.time()
    result = fetch(base + p)
    sec = int(time.time() - t0)  # 只取整數秒
    print(f"{p:<15} 約{sec}秒  {result}")
nobody = fetch("http://127.0.0.1:9/event")  # 沒人在聽的埠
print(f"{'(沒人的埠)':<11} 約0秒  {nobody}")
