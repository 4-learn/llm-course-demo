"""選修 E11 最小範例：Dify 的 HTTP 回應是字串、IF/ELSE 由上往下比。

1. json.loads：把字串變成 dict，裡面的數字才是數字
2. 字串不能跟數字比大小
3. 剛好等於門檻時，>= 和 > 結果不同
4. next(…)：由上往下，找第一個成立的分支
只用標準函式庫。在 repo 根目錄執行：
    python basics/be11_json_compare.py
"""

import json

body = '{"conf": 0.68}'                # HTTP 節點回來的 body：字串
print("1.", type(body).__name__, type(json.loads(body)).__name__)
conf = json.loads(body)["conf"]        # 取出數字 0.68

try:
    body >= 0.68                       # 字串直接比數字
except TypeError as e:
    print("2. TypeError:", e)

print("3.", conf >= 0.68, conf > 0.68)  # 剛好在線上

cases = [(conf >= 0.68, "判瑕疵"), (conf < 0.39, "放行")]
print("4.", next((to for ok, to in cases if ok), "送 VLM"))
