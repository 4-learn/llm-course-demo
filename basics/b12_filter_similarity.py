"""basics/b12_filter_similarity.py：最小範例。

新工具：in 找字、一行篩選 list、用乘法加總算「方向像不像」
在 repo 根目錄執行：
    python basics/b12_filter_similarity.py
"""
docs = ["蘋果是水果。", "茶可以熱飲或冷飲。", "香蕉通常是黃色。"]

# 1. in：左邊這段字，有沒有出現在右邊裡面
print("1.", "蘋果" in "蘋果是水果。", "鳳梨" in "蘋果是水果。")

# 2. 一行篩選：留下「有出現查詢字」的句子
hits = [d for d in docs if "香蕉" in d]
print("2.", hits)

# 3. 沒找到就是空 list
print("3.", [d for d in docs if "鳳梨" in d])

# 4. 兩個向量逐格相乘再加總：越大代表方向越像
a, b, c = [1, 0], [0.9, 0.1], [0, 1]
print("4.", sum(x * y for x, y in zip(a, b)), sum(x * y for x, y in zip(a, c)))
