"""選修 E11：一個流程引擎（模擬）的小引擎——照 workflow.json 的節點和連線走一遍。

conf 從哪來（Python 版和 流程版用同一個分數，才比得出 IF/ELSE 有沒有設錯）：
- 有設環境變數 DETECT_URL：load_cases() 把每張圖 POST 給影像課的 YOLO 偵測服務
  （demo/cascade-flow/detect_service.py），每張只問一次，回的 conf 填進 case。
  圖片放在 CASCADE_IMAGES 資料夾（預設 demo/cascade-flow/images/），檔名 e01.jpg…e05.jpg。
- 沒設 DETECT_URL：【模擬】用 five.csv 的合成 conf。
其他節點：
- http-request 節點：回 /detect 的 body，而且跟 Langflow 的 API Request 一樣是「字串」，
  要靠 code 節點 json.loads 才變成數字。
- llm（視覺）節點：【模擬】回 five.csv 事先寫好的 vlm 欄（不是真的看圖）。
（流程引擎是 50 行 Python；Langflow 實作見 demo/langflow/）
被 run_flow.py、compare.py import 使用；本檔自己不印東西。
"""

import csv
import json
import os
import sys
from pathlib import Path
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen

HERE = Path(__file__).parent
OPS = {"≥": lambda a, b: a >= b, ">": lambda a, b: a > b,     # 流程 IF/ELSE 的
       "<": lambda a, b: a < b, "≤": lambda a, b: a <= b,      # 比較符號
       "=": lambda a, b: a == b}


def source():
    """一行字說明這次的 conf 從哪來（印在輸出第一行）。"""
    if os.environ.get("DETECT_URL"):
        return "conf 來自 DETECT_URL（影像課 YOLO）；VLM 回覆仍是【模擬】"
    return "【模擬】沒設 DETECT_URL：conf 和 VLM 回覆都用 five.csv"


def ask_detect(image_id):
    """把 e01.jpg 這種圖 POST 給 DETECT_URL，回傳 conf（數字）。"""
    url = os.environ["DETECT_URL"]
    folder = Path(os.environ.get("CASCADE_IMAGES", HERE / "images"))
    img = folder / f"{image_id}.jpg"
    if not img.exists():                                  # 圖還沒放進來
        sys.exit(f"找不到 {img}：請把 5 張圖存成 e01.jpg…e05.jpg")
    data = img.read_bytes()                               # 圖片 → bytes
    req = Request(url, data=data, headers={"Content-Type": "image/jpeg"})
    try:
        with urlopen(req, timeout=30) as r:               # 送出 POST
            body = r.read().decode("utf-8")               # body 是字串
    except HTTPError as e:                                # 服務有回，但不是 200
        sys.exit(f"DETECT_URL 回 {e.code}：{e.read().decode('utf-8')}")
    except URLError as e:                                 # 根本連不上
        sys.exit(f"連不到 DETECT_URL（{url}）：請確認影像課的偵測服務已啟動\n"
                 f"  {e.reason}")
    return json.loads(body)["conf"]


_asked = {}                               # 問過的圖不再問（what_if.py 會讀很多次）


def load_cases():
    with open(HERE / "five.csv", encoding="utf-8") as f:
        cases = list(csv.DictReader(f))
    if os.environ.get("DETECT_URL"):                      # 換成真的 YOLO 分數
        for case in cases:
            i = case["image_id"]
            if i not in _asked:
                _asked[i] = ask_detect(i)
            case["conf"] = f"{_asked[i]:.2f}"
    return cases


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
        if kind == "http-request":        # /detect 的 body：字串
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
