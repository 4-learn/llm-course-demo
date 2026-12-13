"""basics/b07_str_format.py：最小範例。

新工具：字串模板 .format()，以及 messages 裡的 system 角色
在 repo 根目錄執行：
    python basics/b07_str_format.py
"""

# 1. 模板：{receipt} 是一個空格，等一下填資料
template = "<receipt>\n{receipt}\n</receipt>"
print("1.", template.format(receipt="合計 NT$120"))

# 2. 同一個模板，換一張收據就好
print("2.", template.format(receipt="付款完成"))

# 3. 想印出真正的大括號：寫兩個 {{ }}
want = "回 {{\"amount\": 數字}}：{x}"
print("3.", want.format(x=120))

# 4. system 放固定規則，user 放這次的資料
rule = "只回一個阿拉伯數字。"
data = template.format(receipt="合計 50")
messages = [
    {"role": "system", "content": rule},
    {"role": "user", "content": data},
]
print("4.", [m["role"] for m in messages])
