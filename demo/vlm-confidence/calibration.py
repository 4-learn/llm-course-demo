"""選修 E08：模型自報的信心度，跟實際對錯對得上嗎？（只用標準函式庫）

讀 ask_confidence.py 存下的 live_records.json（文字模擬 VLM 的結果），
1. 分「答錯」「答對」兩組，各算自報信心度平均
2. 把信心度分箱（每 10 分一箱），算每箱的實際正確率 → 可靠度表
在 repo 根目錄執行：
    python demo/vlm-confidence/calibration.py
"""

import json

with open("demo/vlm-confidence/live_records.json", encoding="utf-8") as f:
    records = [r for r in json.load(f) if r["confidence"] is not None]

# 1. 答錯、答對各一組，比信心度平均
wrong = [r for r in records if not r["correct"]]
right = [r for r in records if r["correct"]]
for name, group in [("答錯", wrong), ("答對", right)]:
    avg = sum(r["confidence"] for r in group) / len(group)
    print(f"{name} {len(group)} 題，"
          f"{name}時自報信心度平均 {avg:.1f}")

# 2. 分箱：95 → 90、72 → 70（100 併進 90 那箱）
bins = {}
for r in records:
    b = min(r["confidence"] // 10 * 10, 90)
    bins.setdefault(b, []).append(r)

for b in sorted(bins):
    group = bins[b]
    acc = sum(r["correct"] for r in group) / len(group)   # True 算 1
    avg = sum(r["confidence"] for r in group) / len(group)
    print(f"自報 {b}~{b + 9 if b < 90 else 100} 分 -> 實際正確率 {acc:.0%}"
          f"（{len(group)} 題，平均自報 {avg:.0f}）")
