"""選修 E12：如果 IF/ELSE 的條件順序排錯，會發生什麼事？

把 gate 節點的四個條件換成不同順序，各跑一次 8 筆請求，
數「送上雲端、卻帶著圖片或個資」的有幾筆（應該是 0）。
【模擬】資料是 requests.jsonl 的合成請求；不呼叫模型。只用標準函式庫。
在 repo 根目錄執行：
    python demo/cloud-local-split/what_if.py
"""

import copy
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from route import load_requests, safety  # noqa: E402
from split_flow import flow_route, load_flow  # noqa: E402

base = load_flow()
reqs = load_requests()
ORDERS = [["has_image", "has_pii", "urgent", "later"],   # 正確：先擋再放
          ["urgent", "has_image", "has_pii", "later"],
          ["later", "has_image", "has_pii", "urgent"],   # 「不急」放第一
          ["has_image", "later", "has_pii", "urgent"]]
print("=== gate 條件順序 vs. 送雲端卻帶圖片／個資 ===")
for order in ORDERS:
    flow = copy.deepcopy(base)
    cases = {c["var"]: c for c in flow["nodes"]["gate"]["cases"]}
    flow["nodes"]["gate"]["cases"] = [cases[v] for v in order]  # 換順序
    bad = safety(reqs, flow_route(flow))
    print(f"{' → '.join(order):40} 外流 {len(bad)} 筆 {bad}")
