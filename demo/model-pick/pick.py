"""選修 E02：「夠用就好」——讀 compare.py 存下的成績，挑出合格裡最省的地端模型。

先定門檻，再看數字（門檻可依現場改）：
  1. 緊急題一題都不能錯（漏掉緊急告警代價最大）
  2. 12 題至少答對 10 題
  3. 每題平均 ≤ 5 秒（告警第一步要快）
  4. 記憶體 ≤ 16 GB（Mac 還要留給看圖模型和服務）
合格的地端模型裡，挑記憶體最少的；雲端只當對照，不參加挑選。
不呼叫模型，只讀 demo/model-pick/results_*.json。在 repo 根目錄執行：
    python demo/model-pick/pick.py
"""

import json
from pathlib import Path

HERE = Path(__file__).parent
NEED_RIGHT = 10      # 至少答對幾題
MAX_SEC = 5          # 每題最多幾秒
MAX_GB = 16          # 記憶體最多幾 GB


def problems(r):
    """回傳這個模型不合格的原因（list）；空的就是合格。"""
    why = []
    if r["urgent_right"] < r["urgent_total"]:
        why.append(f"緊急漏了 {r['urgent_total'] - r['urgent_right']} 題")
    if r["right"] < NEED_RIGHT:
        why.append(f"答對 {r['right']}/{r['total']}，不到 {NEED_RIGHT}")
    if r["sec_per_q"] > MAX_SEC:
        why.append(f"每題 {r['sec_per_q']} 秒，超過 {MAX_SEC}")
    if r["target"] == "local":
        if r["memory_gb"] is None:
            why.append("記憶體沒量到")
        elif r["memory_gb"] > MAX_GB:
            why.append(f"記憶體 {r['memory_gb']} GB，超過 {MAX_GB}")
    return why


results = [json.loads(p.read_text(encoding="utf-8"))
           for p in sorted(HERE.glob("results_*.json"))]
passed = []
for r in results:
    why = problems(r)
    tag = "對照" if r["target"] == "cloud" else "地端"
    mark = "✓" if not why else "✗"
    print(f"{mark} [{tag}] {r['model']}（{r['date']}）")
    print(f"    答對 {r['right']}/{r['total']}｜緊急 "
          f"{r['urgent_right']}/{r['urgent_total']}｜{r['tokens_per_s']} tokens/s"
          f"｜每題 {r['sec_per_q']} 秒｜記憶體 "
          + (f"{r['memory_gb']} GB" if r["memory_gb"] is not None else "—"))
    print("    " + ("合格" if not why else "不合格：" + "、".join(why)))
    if not why and r["target"] == "local":
        passed.append(r)

if passed:
    best = min(passed, key=lambda r: r["memory_gb"])   # 合格裡最省記憶體
    print(f"\n選 {best['model']}：合格裡記憶體最少（{best['memory_gb']} GB）")
elif any(r["target"] == "local" for r in results):
    print("\n量過的地端模型都沒過門檻：放寬門檻、換模型，或改題目再量一次")
else:
    print("\n還沒有地端模型的成績：先在 Mac 跑 compare.py local（待實測）")
