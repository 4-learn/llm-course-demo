"""basics/b17_allowed_answer.py：最小範例。

新工具：.strip()（去掉頭尾空白）、in 清單（是不是合法答案）
模型的回覆不一定照規矩：可能多空白、多標點、亂回別的字。
程式只接受清單裡的出口，其他一律交給人。不需要網路，在 repo 根目錄執行：
    python basics/b17_allowed_answer.py
"""

EXITS = ["退貨說明", "訂單查詢"]   # 合法出口
FALLBACK = "人工確認"              # 都不是 → 交給人

# 假裝這些是模型回來的字（合成資料）
replies = ["退貨說明", "  訂單查詢  ", "退貨說明。", "我覺得是退貨", ""]

for r in replies:
    clean = r.strip()                    # 1. 去掉頭尾空白、換行
    if clean in EXITS:                   # 2. 是合法出口嗎？
        exit_name = clean
    else:
        exit_name = FALLBACK             # 3. 不是 → 交給人
    print("模型回：[" + r + "]", "→", exit_name)
