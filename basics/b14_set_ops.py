"""basics/b14_set_ops.py：最小範例。

新工具：set（集合）的比較與交集 &，加上 enumerate 編號
在 repo 根目錄執行：
    python basics/b14_set_ops.py
"""

row = {"instruction": "退貨期限？", "output": "七日內。"}
# 大括號、沒有冒號 → set
required = {"instruction", "input", "output"}

print("1.", sorted(set(row)))      # 只留欄位名
print("2.", set(row) == required)  # False：少了 input
print("3.", required - set(row))   # 差集：缺哪個欄位

train = {"退貨期限？", "訂單怎麼查？"}
test = {"可以退貨嗎？", "訂單怎麼查？"}
print("4.", train & test)          # 交集：兩邊都有的題目

for i, q in enumerate(["甲", "乙"], start=1):  # 編號
    print(f"5.{i}", q)
