"""這具壞了：corpses/l03/card_check.py

只壞一個地方。修好後，輸出要和 demo/model-card-check/card_check.py 一樣。
讀的是 demo/model-card-check/models.json。
在 repo 根目錄執行：
    python corpses/l03/card_check.py
"""

import json

OK = {"apache-2.0", "mit"}  # 寬鬆授權：可商用，但要保留授權聲明

with open("demo/model-card-check/models.json", encoding="utf-8") as f:
    cards = json.load(f)  # 讀成 list，每個元素是一個 dict

for c in cards:
    size_b = c["params"] / 1e6               # 參數量換成 B（十億）
    laptop = "筆電可試" if size_b <= 4 else "太大"  # 課堂粗估
    zh = "zh" in (c["languages"] or [])      # 標籤有沒有中文
    if c["license"] in OK:
        lic = "可商用"
    elif "nc" in c["license"]:               # nc = NonCommercial
        lic = "不可商用"
    else:
        lic = "自訂授權，要讀條款"
    print(c["id"])
    print(f"  {size_b:.1f}B（{laptop}）｜{c['license']} → {lic}")
    print(f"  中文標籤：{'有' if zh else '沒寫'}｜gated：{c['gated']}"
          f"｜上下文：{c['context'] or '未找到'}")
