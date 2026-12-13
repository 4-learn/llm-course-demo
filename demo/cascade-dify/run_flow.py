"""選修 E11：用「模擬 Dify」引擎跑 5 張圖，印出每張走過哪些節點。

【模擬】沒有 Dify、沒有真的 YOLO／VLM；資料是 five.csv 的合成值。
只用標準函式庫。在 repo 根目錄執行：
    python demo/cascade-dify/run_flow.py
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))   # 找得到 flow_engine.py
from flow_engine import load_cases, load_flow, run  # noqa: E402

flow = load_flow()
for case in load_cases():
    answer, path = run(flow, case)
    print(f"{case['image_id']} conf={case['conf']} → {answer:5} "
          f"| {' → '.join(path)}")
