"""basics/b02_dict_count.py：最小範例。

新工具：dict 計數用的 .get(key, 0)，和 max(..., key=...)
在 repo 根目錄執行：
    python basics/b02_dict_count.py
"""

counts = {}  # 空的 dict：詞 → 出現次數

for word in ["蘋果", "香蕉", "蘋果"]:
    # .get(word, 0)：有就拿舊次數，沒有就當 0
    counts[word] = counts.get(word, 0) + 1

print("1.", counts)                 # 每個詞的次數
print("2.", counts.get("葡萄", 0))  # 沒出現過：0
print("3.", max(counts, key=counts.get))  # 最多的詞
print("4.", sum(counts.values()))   # 總次數
