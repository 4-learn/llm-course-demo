"""請求公共測試端點（需要網路）"""

import requests

try:
    response = requests.get("https://example.com/", timeout=5)  # 最多等 5 秒
    print("status:", response.status_code)
except requests.RequestException as exc:  # 連不上、逾時都算
    print("request failed:", type(exc).__name__)
