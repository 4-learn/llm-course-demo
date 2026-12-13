"""選修 E10：逐張印出級聯的走法（哪一關決定、答對沒）。

和 cascade.py 用同一份「模擬」資料 cases.csv、同樣的 decide() 規則。
分數由高到低排，看得出三區：YOLO 判瑕疵／送 VLM／YOLO 放行。
只用標準函式庫。在 repo 根目錄執行：
    python demo/cascade-python/trace.py
"""

import csv

LOW, HIGH = 0.39, 0.68                # E08 選出的兩條線

with open("demo/cascade-python/cases.csv", encoding="utf-8") as f:
    cases = list(csv.DictReader(f))


def decide(case):
    """級聯：和 cascade.py 的 decide() 相同。"""
    conf = float(case["conf"])
    if conf >= HIGH:
        return "yes", "yolo"
    if conf < LOW:
        return "no", "yolo"
    if case["vlm"] == "unknown":
        return "human", "vlm"
    return case["vlm"], "vlm"


for case in sorted(cases, key=lambda c: -float(c["conf"])):  # 高分在前
    answer, who = decide(case)
    if answer == "human":
        mark = "人工"
    else:
        mark = "✓" if answer == case["label"] else "✗"
    print(f"{case['image_id']} conf={case['conf']} "
          f"label={case['label']:3} → {who:4} {answer:5} {mark}")
