"""這具壞了：corpses/le02/pick_practice.py（只壞一個地方）

修好後，輸出要和 demo/model-pick/pick_practice.py 逐字相同。
選修 E02 練習：用三張「虛構成績單」練習「夠用就好」的挑法。

模型甲、乙、丙和它們的數字都是虛構的（練習用），不是任何模型的實測；
真的成績要在 Mac 上跑 compare.py local 才有（待實測），再交給 pick.py。
規則和 pick.py 相同：緊急不能漏、至少對 10 題、每題 ≤ 5 秒、記憶體 ≤ 16 GB，
合格的裡面挑記憶體最少的。只用標準函式庫。在 repo 根目錄執行：
    python corpses/le02/pick_practice.py
"""

NEED_RIGHT = 10      # 至少答對幾題
MAX_SEC = 5          # 每題最多幾秒
MAX_GB = 16          # 記憶體最多幾 GB

CARDS = [  # 虛構成績單：名字、答對、緊急答對、緊急題數、每題秒數、記憶體 GB
    {"name": "模型甲（大）", "right": 12, "urgent_right": 4, "urgent_total": 4,
     "sec_per_q": 3.8, "memory_gb": 14.0},
    {"name": "模型乙（小）", "right": 11, "urgent_right": 3, "urgent_total": 4,
     "sec_per_q": 1.2, "memory_gb": 3.0},
    {"name": "模型丙（中）", "right": 10, "urgent_right": 4, "urgent_total": 4,
     "sec_per_q": 2.1, "memory_gb": 6.0},
]


def problems(card):
    """回傳不合格的原因（list）；空的就是合格。"""
    why = []
    if card["right"] < card["urgent_total"]:          # 緊急不能漏
        why.append(f"緊急漏了 {card['urgent_total'] - card['urgent_right']} 題")
    if card["right"] < NEED_RIGHT:
        why.append(f"只對 {card['right']} 題")
    if card["sec_per_q"] > MAX_SEC:
        why.append(f"每題 {card['sec_per_q']} 秒太慢")
    if card["memory_gb"] > MAX_GB:
        why.append(f"{card['memory_gb']} GB 太大")
    return why


passed = []
for card in CARDS:
    why = problems(card)
    print(("✓ " if not why else "✗ ") + card["name"],
          "合格" if not why else "、".join(why))
    if not why:
        passed.append(card)

best = min(passed, key=lambda c: c["memory_gb"])   # 合格裡最省的
print(f"選 {best['name']}：{best['right']}/12、"
      f"每題 {best['sec_per_q']} 秒、{best['memory_gb']} GB")
