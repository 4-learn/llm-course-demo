"""basics/b15_zip_sum.py：最小範例。

新工具：zip（兩個 list 一對一配對）＋ sum（True 當 1 加總）
在 repo 根目錄執行：
    python basics/b15_zip_sum.py
"""

expected = [3, 3, 2]   # 預期答案（先寫好）
actual = [3, 2, 2]     # 程式／模型給的答案

for e, a in zip(expected, actual):  # 一次拿一對
    print("1.", e, a, e == a)

print("2.", True + True)  # 2：True 算 1
score = sum(e == a for e, a in zip(expected, actual))
print("3.", score)  # 數到 2 個 True
rate = score / len(expected)  # 2 / 3
print(f"4. {score}/{len(expected)} = {rate:.2f}")
