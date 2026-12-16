"""選修 E19 最小範例：用環境變數當「開關」，決定每一段走真服務還是模擬。

os.environ 像一本「這次執行才有的設定簿」：裡面的值一律是字串。
"0" 也是非空字串，直接拿去 if 會被當成「開」——所以要明確比對 == "1"。
只用標準函式庫、不連網。在 repo 根目錄執行：
    python basics/be19_env_switch.py
    LIVE_VLM=1 python basics/be19_env_switch.py
"""

import os

STEPS = ["LIVE_YOLO", "LIVE_VLM",     # 每段一個開關
         "LIVE_LOCAL", "LIVE_CLOUD"]

for name in STEPS:
    raw = os.environ.get(name, "0")   # 沒設 → 給預設 "0"
    on = raw == "1"                   # 只有 "1" 算開
    where = "真服務" if on else "模擬"
    print(f"{name:10} = {raw!r:4} → {where}")

print("bool('0') =", bool("0"))      # 非空字串都是 True！
print("bool('')  =", bool(""))       # 只有空字串是 False
