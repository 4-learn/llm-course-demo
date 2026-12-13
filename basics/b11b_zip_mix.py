"""basics/b11b_zip_mix.py：最小範例。

新工具：zip() 把兩個 list 一格一格配對；串列推導式 [ ... for ... ] 一次算完一整串
在 repo 根目錄執行：
    python basics/b11b_zip_mix.py
"""

a = [1.0, 0.0]
b = [0.0, 1.0]

# 1. zip：第 0 格配第 0 格、第 1 格配第 1 格
print("1.", list(zip(a, b)))

# 2. 串列推導式：每一對 (x, y) 都算一次，收成新 list
print("2.", [x + y for x, y in zip(a, b)])

# 3. 加權混合：A 占七成、B 占三成
w_a, w_b = 0.7, 0.3
print("3.", [w_a * x + w_b * y for x, y in zip(a, b)])

# 4. 小心：長度不同時，zip 會默默丟掉多的
print("4.", list(zip([1, 2, 3], [10, 20])))
