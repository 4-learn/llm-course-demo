"""basics/b03_json_load.py：最小範例。

新工具：import json、json.loads()、dict 的 .get()
在 repo 根目錄執行：
    python basics/b03_json_load.py
"""

import json  # 讀寫 JSON 格式的工具箱

# 網站 API 回傳的是一串「長得像 dict 的文字」
text = ('{"license": "apache-2.0", '
        '"language": ["en"], "gated": false}')

card = json.loads(text)          # 文字 → Python 的 dict
print("1.", type(card))          # <class 'dict'>
print("2.", card["license"])     # 用 key 拿值
print("3.", card["gated"])       # false 變成 False
print("4.", "zh" in card["language"])  # 有沒有 zh
print("5.", card.get("context", "未找到"))  # 沒這個 key
