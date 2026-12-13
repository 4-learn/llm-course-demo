"""選修 E11：一個「模擬 Dify」的小引擎——照 workflow.json 的節點和連線走一遍。

【模擬】這台機器沒有 Docker，也沒有 Dify：
- http-request 節點：不連網，從 five.csv 查出 E10 /detect「會回的 body」，
  而且跟 Dify 一樣，body 是「字串」，要靠 code 節點 json.loads 才變成數字。
- llm（視覺）節點：回 five.csv 事先寫好的 vlm 欄（不是真的看圖）。
被 run_flow.py、compare.py import 使用；本檔自己不印東西。
"""

import csv
import json
from pathlib import Path

HERE = Path(__file__).parent
OPS = {"≥": lambda a, b: a >= b, ">": lambda a, b: a > b,     # Dify 的
       "<": lambda a, b: a < b, "≤": lambda a, b: a <= b,      # 比較符號
       "=": lambda a, b: a == b}


def load_cases():
    with open(HERE / "five.csv", encoding="utf-8") as f:
        return list(csv.DictReader(f))


def load_flow(path=HERE / "workflow.json"):
    with open(path, encoding="utf-8") as f:
        return json.load(f)


def run(flow, case, ask=None):
    """走一張圖；回傳 (答案, 走過的節點 list)。

    ask：可換成真的問模型的函式（run_flow_live.py 用）；不給就用 five.csv 的 vlm 欄。
    """
    nexts = dict(flow["edges"])           # 一般連線：節點 → 下一個節點
    var = {}                              # 工作流的變數表
    node_id, path = flow["start"], []
    while True:
        node = flow["nodes"][node_id]
        path.append(node_id)
        kind = node["type"]
        if kind == "http-request":        # 模擬 /detect：body 是字串
            var["body"] = json.dumps({"conf": float(case["conf"])})
        elif kind == "code":              # 字串 → dict → 數字
            var["conf"] = json.loads(var["body"])["conf"]
        elif kind == "llm":               # 模擬 VLM 的回覆
            var["vlm_answer"] = ask(case) if ask else case["vlm"]
        elif kind == "if-else":           # 由上往下比，第一個成立的就走
            x = var[node["var"]]
            node_id = next((c["to"] for c in node["cases"]
                            if OPS[c["op"]](x, c["value"])), node["else"])
            continue
        elif kind == "end":
            return node["answer"].format(**var), path
        node_id = nexts[node_id]
