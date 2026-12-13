"""basics/b16_rules_in_order.py：最小範例。

新工具：in、規則清單（list 裡放 tuple）、迴圈裡的 return
在 repo 根目錄執行：
    python basics/b16_rules_in_order.py
"""

# 1. in：一段字有沒有出現在句子裡 → True / False
print("1.", "退貨" in "我想退貨")    # True
print("2.", "退貨" in "我要退款")    # False：字不同

# 2. 規則清單：每條是 (關鍵字, 出口)，越前面越優先
rules = [("退貨", "退貨說明"), ("訂單", "訂單查詢")]


def route(question):
    for keyword, exit_name in rules:  # 一次拿一條規則
        if keyword in question:
            return exit_name          # 命中就回傳並結束
    return "人工確認"                 # 都沒命中：後備


print("3.", route("訂單還沒到，我想退貨"))  # 兩字都有
print("4.", route("嗨"))                    # 都沒有
