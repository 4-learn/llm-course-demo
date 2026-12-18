"""選修 E12：流程引擎（模擬）跑分流工作流，再和 Python 版 route() 逐筆對照。

沿用 E11 模擬引擎的想法：照 split_workflow.json 的節點和連線走一遍。
- code 節點（precheck）：把一筆請求算成四個 True/False（圖片、個資、急件、不急），
  判斷方法和 route.py 共用同一份 RULES，才不會「同一套規則寫兩次」。
- if-else 節點（gate）：由上往下，第一個為 True 的就走；都不是 → else。
- llm 節點：這裡【不呼叫模型】，只記下走到哪個模型供應商（地端／雲端）。
  真的呼叫見 run_live.py。
（流程引擎是 50 行 Python；Langflow 實作見 demo/langflow/）【模擬】資料是 requests.jsonl 的 8 筆合成請求。
只用標準函式庫。在 repo 根目錄執行：
    python demo/cloud-local-split/split_flow.py
"""

import json
import sys
from pathlib import Path

HERE = Path(__file__).parent
sys.path.insert(0, str(HERE))
from route import RULES, load_requests, route, safety  # noqa: E402

FLAGS = dict(zip(["has_image", "has_pii", "urgent", "later"],
                 [hit for _, hit, _ in RULES]))      # 四個旗標 ← 四條規則


def load_flow(path=HERE / "split_workflow.json"):
    with open(path, encoding="utf-8") as f:
        return json.load(f)


def run(flow, req, ask=None):
    """走一筆請求；回傳 (local 或 cloud, 回覆, 走過的節點)。

    ask：真的問模型的函式 ask(route, req)（run_live.py 用）；不給就不呼叫。
    """
    nexts = dict(flow["edges"])                  # 一般連線
    var, node_id, path = {}, flow["start"], []
    while True:
        node = flow["nodes"][node_id]
        path.append(node_id)
        kind = node["type"]
        if kind == "code":                       # 算四個旗標
            var.update({k: f(req) for k, f in FLAGS.items()})
        elif kind == "if-else":                  # 第一個 True 的就走
            node_id = next((c["to"] for c in node["cases"]
                            if var[c["var"]]), node["else"])
            continue
        elif kind == "llm":                      # 哪個供應商
            var["route"] = node["route"]
            var["reply"] = ask(node["route"], req) if ask else ""
        elif kind == "end":
            return var["route"], var["reply"], path
        node_id = nexts[node_id]


def flow_route(flow):
    return lambda r: run(flow, r)[0]


if __name__ == "__main__":
    flow = load_flow()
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
