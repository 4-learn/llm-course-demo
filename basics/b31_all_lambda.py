"""basics/b31_all_lambda.py：最小範例。

新工具：all()（一串 True/False 是否「全部」為 True）、
        lambda（一行寫完的小函式，用來存「檢查規則」）
在 repo 根目錄執行：
    python basics/b31_all_lambda.py
"""

# 1. all：全部 True 才 True；any（第 22 講）：有一個就 True
print("1.", all([True, True]), all([True, False]))
print("2.", any([True, False]))

# 2. lambda：把「怎麼檢查」存成一個值
has_source = lambda reply: "[FAQ-1]" in reply
print("3.", has_source("7 天內可退貨 [FAQ-1]"))
print("4.", has_source("7 天內可退貨"))

# 3. 每一項門檻都要過，才算通過
gates = {"固定測試": True, "權限驗證": True, "保存規則": False}
print("5.", all(gates.values()))
print("6.", [name for name, ok in gates.items() if not ok])
