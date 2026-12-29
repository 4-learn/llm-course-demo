"""驗收 total.py（不要讓 OpenCode 改這個檔案）。

先 cd corpses/l06，再執行：
    python check.py
"""

from total import total

CASES = [
    ([("烏龍茶", 120, 2), ("冷泡茶", 90, 1)], 390),    # 330 ＋ 運費 60
    ([("茶葉禮盒", 450, 1), ("茶杯", 80, 2)], 610),    # 滿 500，免運費
    ([("烏龍茶", 120, 1)], 180),                      # 120 ＋ 運費 60
]

ok = 0
for items, want in CASES:
    got = total(items)
    if got == want:
        ok += 1
        print(f"✓ {items} → {got}")
    else:
        print(f"✗ {items} → {got}（應該是 {want}）")
print(f"{ok}／{len(CASES)} 過關")
