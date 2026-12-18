"""這具壞了：corpses/le11/compare.py（壞在旁邊的 workflow.json）

只壞一個地方。修好後輸出要和
demo/cascade-flow/compare.py 一模一樣。

原本用途：同 5 張圖，Python 版級聯對照 流程版（模擬引擎跑 workflow.json）。
這支 .py 沒壞；壞的是 corpses/le11/workflow.json 裡某個節點的設定，
就像在 Langflow 畫布上點開節點改設定一樣。
【模擬】資料是 demo/cascade-flow/five.csv 的合成值。在 repo 根目錄執行：
    python corpses/le11/compare.py
"""

import sys
from pathlib import Path

sys.path.insert(0, "demo/cascade-flow")
from compare import decide  # noqa: E402
from flow_engine import load_cases, load_flow, run, source  # noqa: E402

flow = load_flow(Path(__file__).parent / "workflow.json")  # 讀這具的流程
print(source())                     # conf 從哪來
cases = load_cases()                # 有 DETECT_URL 就先問完 5 張
same = 0
print("圖片 | conf | Python | 流程  | 一致")
for case in cases:
    py = decide(case)                   # Python 版
    flow_ans, _ = run(flow, case)           # 流程版（模擬）
    same += py == flow_ans
    mark = "✓" if py == flow_ans else "✗"
    print(f"{case['image_id']}  | {case['conf']} | {py:6} | {flow_ans:5} | {mark}")
print(f"一致 {same}/5")
