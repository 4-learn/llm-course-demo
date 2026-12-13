"""basics/be12_route_check.py：最小範例。

新工具：re.search（句子裡「某處」有沒有符合）、bool(list)（空 list 是 False）、
any() 搭配關鍵字清單。E12 分流規則就是用這三個零件組起來。
只用標準函式庫。在 repo 根目錄執行：
    python basics/be12_route_check.py
"""
import re  # 標準函式庫，不用安裝

# 手機號碼：09 開頭共 10 碼，中間可有 -
PHONE = r"09\d{2}-?\d{3}-?\d{3}"
text = "夜班王小明 0912-345-678 回報異音"

# fullmatch：整句要「剛好」是號碼 → None
print("1.", re.fullmatch(PHONE, text))
# search：句子裡某處找得到 → 拿出號碼
print("2.", re.search(PHONE, text).group())

# 空 list 是 False，有東西是 True
print("3.", bool([]), bool(["a.jpg"]))

URGENT = ["馬上", "立刻", "停線"]  # 急件關鍵字
q = "3 號線要不要停線？"
# 清單裡任一個字出現 → True
print("4.", any(w in q for w in URGENT))
