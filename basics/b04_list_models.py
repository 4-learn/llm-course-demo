"""basics/b04_list_models.py：最小範例。

新工具：urllib.request（向網址要資料）和 json（把文字變成 dict）
不需要金鑰，只要有網路。在 repo 根目錄執行：
    python basics/b04_list_models.py
"""

import json
import urllib.request

url = "https://integrate.api.nvidia.com/v1/models"

# 1. 向網址送出 GET，拿回清單（照抄就好）
with urllib.request.urlopen(url, timeout=30) as r:
    print("1. HTTP", r.status)  # 200 代表成功
    data = json.load(r)         # JSON 文字 → dict

# 2. 從 dict 裡取出每個模型的 id
ids = [m["id"] for m in data["data"]]
print("2. 清單共", len(ids), "個模型")
print("3. 第一個：", ids[0])

# 3. 只留名稱裡有 embed 的
embeds = [i for i in ids if "embed" in i]
print("4. 名稱有 embed：", len(embeds), "個")
