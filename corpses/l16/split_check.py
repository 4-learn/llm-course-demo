"""這具壞了：corpses/l16/split_check.py

只壞一個地方。修好後，輸出要和 demo/finetuning-data-check/split_check.py 一樣。
微調前的資料檢查：壞列要擋下、測試題不能出現在訓練資料。

合成資料，只做檢查，不訓練、不需要 GPU。在 repo 根目錄執行：
    python corpses/l16/split_check.py
"""

REQUIRED = {"instruction", "input", "output"}

train = [
    {"instruction": "退貨期限？", "input": "", "output": "收貨後七日內申請。"},
    {"instruction": "訂單怎麼查？", "input": "", "output": "到會員頁查看。"},
    {"instruction": "運費多少？", "input": "", "output": ""},
    {"instruction": "可以開發票嗎？", "input": ""},
    {"instruction": "可以退貨嗎？", "input": "", "output": "可以，七日內。"},
]
test = ["可以退貨嗎？", "付款失敗怎麼辦？"]  # 留出的題目


def problem(row):
    if set(row) != REQUIRED:
        return f"缺欄位 {sorted(REQUIRED - set(row))}"  # 差集
    if not row["output"].strip:
        return "output 是空的"
    return None                      # 沒問題


kept = []
for i, row in enumerate(train, start=1):
    why = problem(row)
    print(f"第 {i} 列：{'OK' if why is None else '拒絕，' + why}")
    if why is None:
        kept.append(row["instruction"])

leak = set(kept) & set(test)          # 交集 = 洩題
print(f"可訓練：{len(kept)} 列；測試：{len(test)} 題")
print("洩題：", sorted(leak) if leak else "無")
