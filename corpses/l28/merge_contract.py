"""這具壞了：corpses/l28/merge_contract.py

只壞一個地方。修好後輸出要和
demo/aggregate-branches/merge_contract.py 一模一樣。

原本用途：兩條分支的結果聚合成同一個形狀
{status, answer, source_route}；只有空白的字串不算有效候選。
資料全是合成的。在 repo 根目錄執行：
    python corpses/l28/merge_contract.py
"""


def result(status, answer=None, route=None):  # 固定三欄
    return {"status": status, "answer": answer,
            "source_route": route}


def aggregate(a=None, b=None):
    cands = []  # 有效候選：(路線, 內容)
    for route, text in (("A", a), ("B", b)):
        # 要是字串，而且去掉空白後不是空的
        if isinstance(text, str):
            cands.append((route, text.strip()))  # 存乾淨版
    if not cands:                  # 一個有效的都沒有
        return result("no_result")
    if len(cands) == 2 and cands[0][1] != cands[1][1]:
        return result("conflict", route="A+B")  # 說法不同
    route, text = cands[0]         # 只有一條，或兩條相同
    return result("ok", text, route)


CASES = [  # (分支 A：官網 API, 分支 B：知識庫)
    ("12/20 冬季市集", None),
    ("   ", "12/20 冬季市集"),
    ({"status": "timeout"}, None),
    ("12/20 冬季市集", "12/21 冬季市集"),
    ("12/20 冬季市集", " 12/20 冬季市集 "),
]
for i, (a, b) in enumerate(CASES, 1):
    print(f"{i}.", aggregate(a, b))
