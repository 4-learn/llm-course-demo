"""basics/b14c_library_lines.py：最小範例（第 14 講第 4 關）。

新工具：一行一行讀 JSONL、try／except 接住壞行、continue、set 交集
JSONL＝一行一筆 JSON。在 repo 根目錄執行：
    python basics/b14c_library_lines.py
"""
import json

lines = ['{"q": "我要借書", "a": "LIB-A"}',
         '{"q": "我要還書"',                  # 少了右括號
         '{"q": "我要預約", "a": "LIB-C"}']

for no, line in enumerate(lines, start=1):    # 編號從 1 開始
    try:
        row = json.loads(line)
    except json.JSONDecodeError:
        print(no, "壞行，跳過")
        continue                              # 直接跳到下一行
    print(no, row["q"], "→", row["a"])

train = {"我要借書", "我要預約"}               # 拿來訓練的題目
test = {"我要還書", "我要借書"}                # 拿來考試的題目
print("交集：", train & test)                 # 兩邊都有 → 洩題
