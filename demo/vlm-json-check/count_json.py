"""E05：逐張檢查模型回覆是不是合法 JSON（離線，不需要 .env）。

讀 ask_stand_in.py 存下來的 replies_<模式>.json（回覆是模擬：
送的是文字替身，不是圖片）。先檢查「格式」，再順便對答案：
檔名 good_ 開頭應該是 no，scratch_ 開頭應該是 yes。
在 repo 根目錄執行：
    python demo/vlm-json-check/count_json.py loose
    python demo/vlm-json-check/count_json.py strict
"""

import json
import sys
from pathlib import Path

KEYS = {"defect", "confidence", "evidence"}       # 規定的三個欄位

mode = sys.argv[1] if len(sys.argv) > 1 else "loose"
path = Path(f"demo/vlm-json-check/replies_{mode}.json")
replies = json.loads(path.read_text())            # {圖檔名: 原始回覆}

ok = right = 0
for name, raw in replies.items():
    try:
        row = json.loads(raw)                     # 文字 → dict
    except json.JSONDecodeError as err:
        print(f"✗ {name:21} 不是 JSON：{err.msg}")
        continue
    if not isinstance(row, dict) or set(row) != KEYS:
        print(f"✗ {name:21} 欄位不對")
        continue
    ok += 1
    answer = "no" if name.startswith("good") else "yes"   # 檔名就是答案
    right += row["defect"] == answer
    print(f"✓ {name:21} defect={row['defect']:4} 答案={answer}")
print(f"合法 JSON：{ok}/{len(replies)}｜答對：{right}/{len(replies)}")
