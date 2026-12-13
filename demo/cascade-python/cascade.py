"""選修 E09：級聯（Python 版）——比較三種配置：只用 YOLO、只用 VLM、級聯。

全部是「模擬」：
- cases.csv 的 24 張測試圖是合成的；conf 是模擬的 YOLO 最高分，
  vlm 欄是事先寫好的「VLM 會回什麼」（yes／no／unknown）。
- 延遲也是模擬的固定值：YOLO 每張 35 ms、VLM 每張 1800 ms。
- 送人工的件數，假設人最後都判對（所以算進答對）。
門檻 LOW、HIGH 沿用 E07 threshold.py 在模擬驗證集選出的 0.39、0.68。
只用標準函式庫。在 repo 根目錄執行：
    python demo/cascade-python/cascade.py
"""

import csv
from collections import Counter

LOW, HIGH = 0.39, 0.68                # E07 選出的兩條線
COST_MS = {"yolo": 35, "vlm": 1800}   # 模擬的每次延遲（毫秒）

with open("demo/cascade-python/cases.csv", encoding="utf-8") as f:
    cases = list(csv.DictReader(f))   # 每列變成一個 dict


def ask_vlm(case):
    """模擬的 VLM：回事先寫好的答案；unknown 就送人工。"""
    if case["vlm"] == "unknown":
        return "human"
    return case["vlm"]


def only_yolo(case):
    """只用 YOLO：conf >= 0.5 就判瑕疵。"""
    answer = "yes" if float(case["conf"]) >= 0.5 else "no"
    return answer, ["yolo"]


def only_vlm(case):
    """只用 VLM：每張都問。"""
    return ask_vlm(case), ["vlm"]


def decide(case):
    """級聯：有把握就提早 return，沒把握才往下走。"""
    conf = float(case["conf"])          # CSV 讀進來是字串
    if conf >= HIGH:
        return "yes", ["yolo"]          # 很像瑕疵：YOLO 決定
    if conf < LOW:
        return "no", ["yolo"]           # 很像良品：YOLO 決定
    return ask_vlm(case), ["yolo", "vlm"]  # 中間：再問 VLM


print(f"{'config':8} {'accuracy':>8} {'avg_ms':>6} "
      f"{'vlm_calls':>9} {'to_human':>8}")
for name, rule in [("yolo", only_yolo), ("vlm", only_vlm),
                   ("cascade", decide)]:
    tally = Counter()                   # 計數器：沒出現過的鍵是 0
    for case in cases:
        answer, steps = rule(case)
        tally.update(steps)             # 每個用到的模型各 +1
        tally["ms"] += sum(COST_MS[s] for s in steps)
        if answer == "human":
            tally["human"] += 1         # 送人工：假設人判對
        if answer in ("human", case["label"]):
            tally["correct"] += 1
    n = len(cases)
    print(f"{name:8} {tally['correct']:>5}/{n} "
          f"{tally['ms'] / n:>6.0f} {tally['vlm']:>9} "
          f"{tally['human']:>8}")
