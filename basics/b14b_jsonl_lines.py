"""basics/b14b_jsonl_lines.py：最小範例。

新工具：with open(...) 一行一行讀檔、isinstance（檢查型別）、continue（跳過這一輪）
JSONL = 一行一筆 JSON。在 repo 根目錄執行：
    python basics/b14b_jsonl_lines.py
"""

import json

# 1. 先寫一個三行的小檔（第 2 行少了右括號）
with open("/tmp/b33.jsonl", "w", encoding="utf-8") as f:
    f.write('{"q": "卡紙", "a": "故障"}\n')
    f.write('{"q": "幾點關門"\n')
    f.write('{"q": 42, "a": "詢問"}\n')

# 2. 一行一行讀；enumerate 幫每行編號（從 1 開始）
with open("/tmp/b33.jsonl", encoding="utf-8") as f:
    for no, line in enumerate(f, start=1):
        try:
            row = json.loads(line)
        except json.JSONDecodeError:
            print(no, "壞行，跳過")
            continue                    # 直接跳到下一行
        # 3. isinstance：q 是不是字串？
        print(no, isinstance(row["q"], str), row)
