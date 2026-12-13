"""這具壞了：corpses/l16/route_table.py

只壞一個地方。修好後，每一行都要是 ✓，輸出和
demo/workflow-graph/route_table.py 一模一樣。

原本用途：把流程圖寫成規則表，再用固定案例走過每個出口。

圖形化工具（Dify、Langflow 等）的「分類節點」背後就是規則：
由上往下比，第一個命中的決定出口；
都沒命中就走 fallback（後備出口）。
在 repo 根目錄執行：
    python corpses/l16/route_table.py
"""

# 規則表：(關鍵字, 出口)，越前面越優先
RULES = [("退貨", "退貨說明"), ("訂單", "訂單查詢")]
FALLBACK = "人工確認"                     # 都沒命中的出口


def classify(question):
    for keyword, exit_name in RULES:      # 由上往下比
        if keyword in question:
            return exit_name, keyword     # 出口、命中的字
        return FALLBACK, "-"              # 後備出口


CASES = [  # (問題, 預期出口)：先寫答案，像第 15 講
    ("退貨要幾天？", "退貨說明"),
    ("我的訂單到哪了？", "訂單查詢"),
    ("嗨", "人工確認"),
    ("訂單還沒到，我想退貨", "退貨說明"),
]
counts = {"退貨說明": 0, "訂單查詢": 0, "人工確認": 0}
for question, expected in CASES:
    got, hit = classify(question)
    counts[got] += 1                      # 這個出口 +1
    mark = "✓" if got == expected else "✗"
    print(f"{mark} {question} -[{hit}]-> {got}")
print("每個出口走過幾次：", counts)
