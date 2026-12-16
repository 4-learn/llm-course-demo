"""選修 E13：先用程式統計一週告警（每天幾件、哪類最多、哪個時段），寫成 stats.json。

數字由程式算，不交給模型算：程式數一次、數一百次都一樣。
讀 alerts_week.csv（make_week.py 產生的合成資料，模擬）。
只用標準函式庫。在 repo 根目錄執行：
    python demo/weekly-report/stats.py
"""

import csv
import json
from collections import Counter
from pathlib import Path

HERE = Path(__file__).parent
WEEKDAY = "一二三四五六日"


def slot_of(hour):
    """把 0–23 點分成 4 個時段。"""
    if hour < 6:
        return "00-05時"
    if hour < 12:
        return "06-11時"
    if hour < 18:
        return "12-17時"
    return "18-23時"


with (HERE / "alerts_week.csv").open(encoding="utf-8") as f:
    rows = list(csv.DictReader(f))        # 每列變成一個 dict

per_day, per_kind, per_slot, per_line = Counter(), Counter(), Counter(), Counter()
night = Counter()                         # 每類在 00-05 時有幾件
for r in rows:
    day = r["time"][:10]                  # "2026-12-07"
    hour = int(r["time"][11:13])          # "00:28" 的 00 → 0
    per_day[day] += 1
    per_kind[r["kind"]] += 1
    per_slot[slot_of(hour)] += 1
    per_line[r["line"]] += 1
    if slot_of(hour) == "00-05時":
        night[r["kind"]] += 1

days = sorted(per_day)
peak = max(days, key=per_day.get)         # 件數最多的那天
peak_kind = Counter(r["kind"] for r in rows if r["time"][:10] == peak)
stats = {
    "期間": f"{days[0]} ~ {days[-1]}",
    "總件數": len(rows),
    "每天": {d[5:] + f"({WEEKDAY[i]})": per_day[d] for i, d in enumerate(days)},
    "類型": dict(per_kind.most_common()),
    "時段": dict(sorted(per_slot.items())),
    "產線": dict(sorted(per_line.items())),
    "夜間00-05時各類": dict(night.most_common()),
    "最多的一天": peak[5:],
    "最多那天各類": dict(peak_kind.most_common()),
    "最多的類型": per_kind.most_common(1)[0][0],
    "最多的時段": per_slot.most_common(1)[0][0],
}

(HERE / "stats.json").write_text(
    json.dumps(stats, ensure_ascii=False, indent=1), encoding="utf-8")
for key, value in stats.items():
    print(f"{key}：{value}")
print(f"→ 寫出 stats.json（{len(rows)} 筆合成告警，模擬）")
