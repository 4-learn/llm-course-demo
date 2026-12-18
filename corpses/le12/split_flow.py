"""這具壞了：corpses/le12/split_flow.py（壞在旁邊的 split_workflow.json）

只壞一個地方。修好後輸出要和
demo/cloud-local-split/split_flow.py 一模一樣。

原本用途：8 筆請求，Python 版分流 route() 對照 流程版（模擬引擎跑 split_workflow.json），
最後檢查「送上雲端的，有沒有帶圖片或個資」。
這支 .py 沒壞；壞的是 corpses/le12/split_workflow.json 裡某個節點的設定，
就像在 Langflow 畫布上點開節點改設定一樣。
【模擬】資料是 demo/cloud-local-split/requests.jsonl 的合成請求。在 repo 根目錄執行：
    python corpses/le12/split_flow.py
"""

import sys
from pathlib import Path

sys.path.insert(0, "demo/cloud-local-split")
from route import load_requests, route, safety  # noqa: E402
from split_flow import flow_route, load_flow, run  # noqa: E402

flow = load_flow(Path(__file__).parent / "split_workflow.json")  # 讀這具的流程
reqs = load_requests()
print("【模擬】8 筆合成請求；llm 節點不呼叫模型")
print("id | Python | 流程  | 一致")
same = 0
for r in reqs:
    py, flow_ans = route(r)[0], run(flow, r)[0]
    same += py == flow_ans
    print(f"{r['id']} | {py:6} | {flow_ans:5} | {'✓' if py == flow_ans else '✗'}")
print(f"一致 {same}/{len(reqs)}")
bad = safety(reqs, flow_route(flow))
print("安全檢查：", "✓ 送雲端的都沒有圖片和個資" if not bad else f"✗ {bad}")
