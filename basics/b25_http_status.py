"""basics/b25_http_status.py：最小範例。

新工具：HTTP 狀態碼、requests 的 timeout、
多個 except（等太久、連不上是兩種錯）
不需要網路（故意連一個沒人在聽的本機位置）。
在 repo 根目錄執行：
    python basics/b25_http_status.py
"""

import requests

# 1. 狀態碼看第一個數字：2 成功、4 我方、5 對方
KIND = {2: "成功", 4: "請求有問題（我方）",
        5: "服務有問題（對方）"}
for code in (200, 404, 503):
    print("1.", code, KIND[code // 100])  # // 是取整數商

# 2. 連一個沒人在聽的位置：最多等 1 秒
try:
    requests.get("http://127.0.0.1:9/", timeout=1)
except requests.ConnectionError as e:
    print("2. 連不上：", type(e).__name__)

# 3. 等太久（ReadTimeout）不是連不上（ConnectionError）→ 兩個都要接
print("3.", issubclass(requests.ReadTimeout, requests.ConnectionError))
