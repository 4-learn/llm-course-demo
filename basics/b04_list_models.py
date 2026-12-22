"""basics/b04_list_models.py：最小範例。

新工具：urllib.request（向網址要資料）和 json（把文字變成 dict）
NVIDIA 的清單不需要金鑰，只要有網路。在 repo 根目錄執行：
    python basics/b04_list_models.py
（.env 換成別的線時，會改查那一家的清單，並帶上金鑰）
"""

import json
import os
import urllib.request

from dotenv import load_dotenv

load_dotenv()  # 有 .env 就讀；沒有也能跑
base = os.environ.get("LLM_BASE_URL", "https://integrate.api.nvidia.com/v1")
url = base.rstrip("/") + "/models"
key = os.environ.get("LLM_API_KEY", "")
head = {"Authorization": "Bearer " + key} if key else {}
req = urllib.request.Request(url, headers=head)

# 1. 向網址送出 GET，拿回清單（照抄就好）
with urllib.request.urlopen(req, timeout=30) as r:
    print("1. HTTP", r.status)  # 200 代表成功
    data = json.load(r)         # JSON 文字 → dict

# 2. 從 dict 裡取出每個模型的 id
ids = [m["id"] for m in data["data"]]
print("2. 清單共", len(ids), "個模型")
print("3. 第一個：", ids[0])

# 3. 只留名稱裡有 embed 的
embeds = [i for i in ids if "embed" in i]
print("4. 名稱有 embed：", len(embeds), "個")
