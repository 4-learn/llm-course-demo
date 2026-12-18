"""選修 E11 Workshop：同 5 張圖，Python 版（E10 的 decide）對照 流程版。

Python 版：直接寫 if／return（和 demo/cascade-python 同規則）。
流程版：用流程引擎（模擬）跑 workflow.json。
不一致的列會標 ✗，要找出是哪個節點設定不同。
沒設 DETECT_URL：【模擬】資料是 five.csv 的合成值。只用標準函式庫。在 repo 根目錄執行：
    python demo/cascade-flow/compare.py
有影像課的偵測服務（見 detect_service.py）：
    DETECT_URL=http://localhost:8010/detect python demo/cascade-flow/compare.py
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from flow_engine import load_cases, load_flow, run, source  # noqa: E402

LOW, HIGH = 0.39, 0.68                  # E08 選出的兩條線


def decide(case):
    """Python 版級聯（E10）：conf ≥ HIGH 判瑕疵、< LOW 放行，中間問 VLM。"""
    conf = float(case["conf"])
    if conf >= HIGH:
        return "yes"
    if conf < LOW:
        return "no"
    return "human" if case["vlm"] == "unknown" else case["vlm"]


if __name__ == "__main__":             # 被 import 時不跑下面
    flow = load_flow()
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
