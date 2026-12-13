"""basics/b22_group_latest.py：最小範例。

新工具：dict.setdefault（把同一個 ID 的資料收在一起）、max(..., key=...)
在 repo 根目錄執行：
    python basics/b22_group_latest.py
"""
rows = [  # 同一份文件有兩個版本
    {"id": "KB-01", "ver": 1, "text": "七日內可退貨"},
    {"id": "KB-02", "ver": 1, "text": "會員頁查配送"},
    {"id": "KB-01", "ver": 2, "text": "十日內可退貨"},
]

# 1. setdefault：這個 ID 還沒有清單就先開一個，再把資料放進去
groups = {}
for row in rows:
    groups.setdefault(row["id"], []).append(row)
# 每個 ID 有幾版
print("1.", {k: len(v) for k, v in groups.items()})

# 2. max(key=)：拿 ver 來比，回傳最大的那一筆（照抄就好）
latest = max(groups["KB-01"], key=lambda r: r["ver"])
print("2.", latest["id"], latest["ver"], latest["text"])

# 3. 查不到的 ID：用 .get 給空清單，不會報錯
print("3.", groups.get("KB-99", []))
