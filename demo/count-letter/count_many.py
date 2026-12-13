"""讓程式做精確計算：同一個函式，數很多個字。

在 repo 根目錄執行：
    python demo/count-letter/count_many.py
"""


def count_letter(word, letter):
    # 先全部變小寫，再數：不分大小寫
    return word.lower().count(letter.lower())


# 每一組：(單字, 要數的字母, 正確答案)
cases = [
    ("Strawberry", "r", 3),
    ("banana", "a", 3),
    ("Mississippi", "s", 4),
    ("", "r", 0),       # 空字串：0 次
    ("Rr", "r", 2),     # 大寫 R 也算
]

for word, letter, expected in cases:
    got = count_letter(word, letter)
    mark = "✓" if got == expected else "✗"
    print(f"{mark} {word!r} 裡有 {got} 個 {letter}"
          f"（正確答案 {expected}）")
