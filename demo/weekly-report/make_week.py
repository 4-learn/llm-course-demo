"""選修 E13：產生「一週告警紀錄」的合成資料 alerts_week.csv（模擬）。

不是現場資料：用固定亂數種子產生，每次跑出來都一模一樣。
情境：兩條產線（A、B）的瑕疵檢測，E12 分流後「不急的」告警先存起來，
一週後再整理。欄位：time（時間）、line（產線）、kind（告警類型）、conf（信心度）。
只用標準函式庫。在 repo 根目錄執行：
    python demo/weekly-report/make_week.py
"""

import csv
import random
from datetime import datetime, timedelta
from pathlib import Path

OUT = Path(__file__).parent / "alerts_week.csv"
START = datetime(2026, 12, 7)          # 週一
rng = random.Random(13)                # 固定種子 → 每次一樣

# 每種告警的「基本量」與比較常出現的時段（模擬的現場規律）
KINDS = {
    "scratch": 9,        # 刮痕：白天量多
    "stain": 5,          # 髒污：夜班燈光暗時變多
    "dent": 3,           # 凹痕
    "lens_blocked": 1,   # 鏡頭被擋
}

rows = []
for day in range(7):
    date = START + timedelta(days=day)
    for kind, base in KINDS.items():
        n = base + rng.randint(-1, 2)
        if kind == "scratch" and day == 3:
            n += 14                      # 週四換模具，刮痕暴增
        if day >= 5:
            n = max(1, n // 2)           # 週末產量減半
        for _ in range(n):
            if kind in ("stain", "lens_blocked") and rng.random() < 0.7:
                hour = rng.choice([22, 23, 0, 1, 2, 3, 4, 5])   # 夜班
            else:
                hour = rng.randint(6, 21)
            t = date + timedelta(hours=hour, minutes=rng.randint(0, 59))
            line = "B" if rng.random() < (0.7 if kind == "scratch" else 0.5) else "A"
            conf = round(rng.uniform(0.55, 0.98), 2)
            rows.append({"time": t.strftime("%Y-%m-%d %H:%M"), "line": line,
                         "kind": kind, "conf": conf})

rows.sort(key=lambda r: r["time"])
with OUT.open("w", newline="", encoding="utf-8") as f:
    writer = csv.DictWriter(f, fieldnames=["time", "line", "kind", "conf"])
    writer.writeheader()
    writer.writerows(rows)
print(f"寫出 {OUT.name}：{len(rows)} 筆（模擬）")
