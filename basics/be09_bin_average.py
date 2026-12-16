"""選修 E09 最小範例：把分數「分箱」，再算每一箱的平均與正確率。

6 筆「模擬」紀錄：(自報信心度, 這次有沒有答對)。只用標準函式庫。
在 repo 根目錄執行：
    python basics/be09_bin_average.py
"""

records = [(95, True), (92, True), (98, False),
           (72, True), (75, False), (78, False)]

# 1. // 是「整除」：只留商、丟掉餘數
print("1.", 95 // 10, 72 // 10, 95 // 10 * 10)

# 2. True 加起來會當 1、False 當 0
print("2.", sum([True, False, True]))

# 3. setdefault：箱子不存在就先放一個空 list
bins = {}
for conf, ok in records:
    bins.setdefault(conf // 10 * 10, []).append(ok)
print("3.", bins)

# 4. 每一箱：答對幾成？
for b in sorted(bins):
    oks = bins[b]
    print(f"4. 自報 {b} 多分：{sum(oks)}/{len(oks)} 答對"
          f" = {sum(oks) / len(oks):.0%}")
