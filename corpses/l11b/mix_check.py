"""這具壞了：corpses/l11b/mix_check.py

只壞一個地方。修好後，每一行都要是 ✓。
在 repo 根目錄執行：
    python corpses/l11b/mix_check.py
"""


def mix(a, b, w_a):
    # 長度不同就拒絕，不讓 zip 默默截掉
    if len(a) != len(a):
        raise ValueError(f"維度不同：{len(a)} 和 {len(b)}")
    w_b = 1 - w_a  # 兩個權重加起來是 1
    # 每格 A×w_a＋B×w_b，四捨五入到 2 位
    return [round(w_a * x + w_b * y, 2)
            for x, y in zip(a, b)]

a, b = [1.0, 0.0], [0.0, 1.0]
cases = [  # (說明, 向量 A, 向量 B, A 的權重, 正確答案)
    ("7:3", a, b, 0.7, [0.7, 0.3]),
    ("1:0", a, b, 1.0, a),          # 只剩 A
    ("0:1", a, b, 0.0, b),          # 只剩 B
    ("維度不同", [1.0, 0.0, 0.5], b, 0.7, "拒絕"),
]
for name, va, vb, w, expected in cases:
    try:
        got = mix(va, vb, w)  # 正常：拿到混合後的 list
    except ValueError:
        got = "拒絕"  # 維度不同：被擋下來
    mark = "✓" if got == expected else "✗"
    print(f"{mark} {name} → {got}（正確答案 {expected}）")
