"""把 measure.py 存下的結果排成一張表：中位數，加上回覆有沒有照白名單格式。

不連網，只讀 demo/latency-compare/results_*.json。在 repo 根目錄執行：
    python demo/latency-compare/summarize.py
還沒在 Mac 上跑過 local 的，會印【待實測】，不會補假數字。
"""

import json
import statistics
from pathlib import Path

FOLDER = Path("demo/latency-compare")
ACTIONS = ["降速運轉", "停機並通知值班", "通知維修", "持續觀察"]  # 白名單
ORDER = ["local", "local_nothink", "cloud", "cloud_nothink"]


def follows_format(reply):
    """「動作｜理由」，而且動作在白名單裡才算照做。"""
    action = reply.replace("|", "｜").split("｜")[0].strip()
    return action in ACTIONS


def summarize(path):
    data = json.loads(path.read_text(encoding="utf-8"))
    runs = data["runs"]
    firsts = [r["first"] for r in runs if r["first"] is not None]
    totals = [r["total"] for r in runs]
    ok = sum(follows_format(r["reply"]) for r in runs)
    first = f"{statistics.median(firsts):6.2f}" if firsts else "   ---"
    return (f"{data['target']:<14}{len(runs):>3} 次  "
            f"第一個字 {first} s  "
            f"總共 {statistics.median(totals):6.2f} s  "
            f"照格式 {ok}/{len(runs)}  {data['date']}")


print("同一則告警（A3 馬達 92°C），各跑幾次取中位數")
for tag in ORDER:
    path = FOLDER / f"results_{tag}.json"
    if path.exists():
        print(summarize(path))
    elif tag == "local":
        print(f"{tag:<14}【待實測】沒有 {path.name}："
              "上 Mac 跑 measure.py local 5")
