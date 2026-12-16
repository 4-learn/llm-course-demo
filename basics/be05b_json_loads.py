"""basics/be05b_json_loads.py：最小範例。

新工具：json.loads（把文字變成 dict）＋ try/except（失敗時不讓程式當掉）
在 repo 根目錄執行：
    python basics/be05b_json_loads.py
"""

import json  # 標準函式庫，不用安裝

text = '{"defect": "no", "evidence": "表面平整"}'
row = json.loads(text)          # 文字 → dict
print("1.", type(row).__name__)  # dict
print("2.", row["defect"])       # no

# 模型常在 JSON 外面多包一層 ```json，就不是合法 JSON
bad = '```json\n{"defect": "yes"}\n```'
try:
    json.loads(bad)
except json.JSONDecodeError as err:  # 解析失敗會跳到這裡
    print("3. 不是 JSON：", err.msg)

# 值要在三選一裡
print("4.", row["defect"] in ("yes", "no", "unknown"))
