"""basics/b22_any_groups.py：最小範例。

新工具：any()（一串 True/False 裡有沒有一個 True）、dict 的 .items()、
把「所有命中的」收進一個 list，而不是命中第一個就停。
在 repo 根目錄執行：
    python basics/b22_any_groups.py
"""

# 1. any()：只要有一個是 True，結果就是 True
print("1.", any([False, True, False]))
print("2.", any([False, False]))

# 2. 一組同義詞，任一個出現在句子裡就算命中（括號裡那段照抄就好）
words = ["退貨", "退款", "退掉"]
q = "我想把買的東西退掉"
print("3.", any(w in q for w in words))

# 3. dict 的 .items()：一次拿出「名字、內容」兩個值
groups = {"退貨": ["退貨", "退款"], "訂單": ["訂單", "配送"]}
for name, ws in groups.items():
    print("4.", name, ws)

# 4. 收集所有命中的組，不是只拿第一個
q = "退款後訂單還會配送嗎？"
hits = [name for name, ws in groups.items() if any(w in q for w in ws)]
print("5.", hits, len(hits))
