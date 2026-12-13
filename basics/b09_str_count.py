"""basics/b09_str_count.py：最小範例。

新工具：字串的 .lower() 和 .count()
在 repo 根目錄執行：
    python basics/b09_str_count.py
"""

word = "Strawberry"

# 1. count：數一個字母出現幾次（大小寫算不同字）
print("1.", word.count("r"))          # 小寫 r
print("2.", word.count("S"))          # 大寫 S
print("3.", word.count("s"))          # 小寫 s：0 次，因為只有大寫 S

# 2. lower：全部變小寫，再數，就不分大小寫
print("4.", word.lower())             # 變成 strawberry
print("5.", word.lower().count("s"))  # 這次數得到 1 次

# 3. count 也能數一串字
print("6.", "banana".count("an"))     # an 出現 2 次
