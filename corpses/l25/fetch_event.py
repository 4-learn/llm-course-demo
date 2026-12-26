"""這具壞了：corpses/l25/fetch_event.py

只壞一個地方。修好後輸出要和
demo/http-get/fetch_event.py 一模一樣。

原本用途：向外部服務要活動資料，每種失敗都有明確出口
（http_error／unreachable／timeout／bad_format）。
外部服務用同資料夾的 fake_service.py 在本機模擬，
不需要網路。在 repo 根目錄執行：
    python corpses/l25/fetch_event.py
"""

import time

import requests

from fake_service import start

NEED = ("name", "date")  # 下游模板要用的欄位


def fetch(url, timeout=1):
    try:
        r = requests.get(url, timeout=timeout)  # 最多等
    except requests.Timeout:   # 等太久
        return {"status": "timeout"}
    except requests.ConnectionError:  # 根本連不上
        return {"status": "unreachable"}
    data = r.json()            # 文字 → dict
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
