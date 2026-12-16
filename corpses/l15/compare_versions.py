"""這具壞了：corpses/l15/compare_versions.py

只壞一個地方。修好後，輸出要和 demo/exact-match-evaluation/compare_versions.py 一樣。
用同一份固定案例，比較改版前後：分數＋失敗明細。

規格：數字母「不分大小寫」。純 Python，不呼叫模型。
在 repo 根目錄執行：
    python corpses/l15/compare_versions.py
"""

# 固定案例：(文字, 字母, 預期)；先寫好，改版時不動
CASES = [
    ("strawberry", "r", 3),
    ("banana", "a", 3),
    ("apple", "p", 2),
    ("kiwi", "z", 0),
    ("Strawberry", "r", 3),
    ("", "r", 0),
    ("Rr", "r", 2),
    ("Banana", "A", 3),
]


def v1(text, char):
    return text.count(char)                  # 舊版：分大小寫


def v2(text, char):
    return text.lower().count(char)  # 新版：不分


def evaluate(name, fn):
    fails = []
    for text, char, expected in CASES:
        actual = fn(text, char)
        if actual != expected:               # 不一樣就記下來
            fails.append(f"{text!r}/{char}: "
                         f"預期 {expected}，實際 {actual}")
    score = len(CASES) - len(fails)
    rate = score / len(CASES)
    print(f"{name}: {score}/{len(CASES)} = {rate:.2f}")  # 分數
    for f in fails:
        print("   ✗", f)                   # 失敗明細


evaluate("v1", v1)
evaluate("v2", v2)
