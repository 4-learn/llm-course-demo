"""basics/b12_dict_records.py：最小範例。

新工具：list 裡放 dict（一筆資料＝內容＋來源）、for 找第一個符合的字
在 repo 根目錄執行：
    python basics/b12_dict_records.py
"""
# 1. 每一筆資料是一個 dict：來源 ID 和內容綁在一起
docs = [
    {"source": "A", "text": "課程每週三下午上課。"},
    {"source": "B", "text": "作業請在週五前繳交。"},
]
print("1.", docs[1]["source"], docs[1]["text"])

# 2. 篩選時整筆留下，來源就不會弄丟
hits = [d for d in docs if "繳交" in d["text"]]
print("2.", hits)

# 3. for 找問題裡第一個出現的關鍵字，找到就 return
def pick_keyword(question, keywords):
    for word in keywords:
        if word in question:
            return word
    return None  # 一個都沒有：回傳 None（「沒有東西」）

print("3.", pick_keyword("作業何時繳交？", ["上課", "作業"]))
print("4.", pick_keyword("可以退費嗎？", ["上課", "作業"]))
