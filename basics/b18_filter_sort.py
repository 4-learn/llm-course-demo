"""basics/b18_filter_sort.py：最小範例。

新工具：dict.get、list 篩選、sorted(..., key=...)
在 repo 根目錄執行：
    python basics/b18_filter_sort.py
"""

notes = [
    {"who": "市府", "time": "10:00", "date": "11-01"},
    {"who": "匿名", "time": "14:00"},          # 沒有日期
    {"who": "市府", "time": "15:00", "date": "11-05"},
]

# 1. .get：欄位不存在不報錯，回 None 或你給的預設值
print("1.", notes[1].get("date"))
print("2.", notes[1].get("date", "（沒寫日期）"))

# 2. 篩選：只留有日期的那幾筆
dated = [n for n in notes if n.get("date")]
print("3.", len(dated), "筆有日期")

# 3. 排序：key＝拿什麼來比（照抄就好），[-1]＝最後一筆
newest = sorted(dated, key=lambda n: n["date"])[-1]
print("4.", newest["who"], newest["date"], newest["time"])
