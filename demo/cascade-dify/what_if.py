"""選修 E11：IF/ELSE 的比較符號差一個「=」，Dify 版和 Python 版會差幾張？

把 workflow.json 的 gate 節點，LOW 用 < 或 ≤、HIGH 用 ≥ 或 >，
四種組合各跑一次 5 張圖，和 Python 版（compare.py 的 decide）比對；
最後再試：兩個條件對調順序，結果會不會變。
【模擬】資料是 five.csv 的合成值。只用標準函式庫。在 repo 根目錄執行：
    python demo/cascade-dify/what_if.py
"""

import copy
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from compare import decide  # noqa: E402
from flow_engine import load_cases, load_flow, run  # noqa: E402

base = load_flow()
print("=== 比較符號的四種組合（Python 版：≥ HIGH、< LOW）===")
for high_op in ["≥", ">"]:
    for low_op in ["<", "≤"]:
        flow = copy.deepcopy(base)              # 複製一份再改，不動原檔
        high, low = flow["nodes"]["gate"]["cases"]
        high["op"], low["op"] = high_op, low_op
        diff = [c["image_id"] for c in load_cases()
                if run(flow, c)[0] != decide(c)]
        print(f"HIGH {high_op} 0.68、LOW {low_op} 0.39 → "
              f"不一致 {len(diff)} 張 {diff}")

print("=== 兩個條件對調順序（先比 LOW，再比 HIGH）===")
flow = copy.deepcopy(base)
flow["nodes"]["gate"]["cases"].reverse()        # list 反過來
diff = [c["image_id"] for c in load_cases()
        if run(flow, c)[0] != decide(c)]
print(f"順序對調 → 不一致 {len(diff)} 張 {diff}")
