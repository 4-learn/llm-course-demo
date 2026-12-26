"""匯入 demo/langflow/flows/*.json 到你的 Langflow，逐一用固定案例跑一次，印出 ✓／✗。

只檢查「不呼叫模型」的流程（結果每次相同）；有模型的流程請在 Playground 手動試。
需要：Langflow 已啟動，以及一把 Langflow API 金鑰（Settings → Langflow API Keys 建立）。
    .env 填 LANGFLOW_URL、LANGFLOW_API_KEY（見 .env.example 的 Langflow 段）
    python demo/langflow/check_flows.py
第 19、25 講要先開服務：order_service.py（8018）、fake_service.py（8024）。
"""
import json
import os
import sys
from pathlib import Path

import requests
from dotenv import load_dotenv

load_dotenv(".env")                       # 讀 repo 根目錄的 .env
URL = os.environ.get("LANGFLOW_URL", "http://127.0.0.1:7860").rstrip("/")
KEY = os.environ.get("LANGFLOW_API_KEY")
FLOWS = Path(__file__).with_name("flows")

# 檔名 → [(輸入, 預期輸出)]：預期輸出和對應的 Python 範例相同
CASES = {
    "l16_rule_table": [("退貨要幾天？", "退貨說明"), ("我的訂單到哪了？", "訂單查詢"),
                       ("嗨", "人工確認"), ("訂單還沒到，我想退貨", "退貨說明")],
    "l21_split_nodes": [("  想辦理退貨  ", "退貨流程"), ("配送到哪了？", "配送查詢"),
                        ("你好", "一般問答流程"), ("   ", "請輸入問題"), ("\u3000\t", "請輸入問題")],
    "l23_loop": [("交通？；夜市？；住宿？；天氣？；美食？",
                  "1. ok：高鐵約 1.5 小時、台鐵約 4 小時\n2. ok：六合夜市、瑞豐夜市\n3. not_found：None\n\n成功 2／處理 3，略過 2")],
    "l26_aggregate": [("4", "{'status': 'conflict', 'answer': None, 'source_route': 'A+B'}"),
                      ("2", "{'status': 'ok', 'answer': '12/20 冬季市集', 'source_route': 'B'}")],
    "l27_chat_entry": [("查  冬季市集", "冬季市集：12/20（六）10-17 點（來源：活動資料庫）"),
                       ("查 跨年晚會", "查詢沒回應，請稍後再試（不代表沒有跨年晚會）")],
    "e11_cascade": [("e05", "yes"), ("e04", "yes"), ("e02", "no")],
    "e11_cascade_gt_bug": [("e05", "human")],          # 故意壞掉的版本：> 0.68
}


def call(method, path, body=None):
    r = requests.request(method, URL + path, json=body,       # json=：dict 自動轉 JSON
                         headers={"x-api-key": KEY}, timeout=120)
    r.raise_for_status()                                       # 不是 2xx 就停下來報錯
    return r.json() if r.content else None                     # DELETE 可能沒有內容


def run(flow_id, text):
    r = call("POST", f"/api/v1/run/{flow_id}?stream=false",
             {"input_value": text, "input_type": "chat", "output_type": "chat"})
    return [res["results"]["message"]["text"] for o in r["outputs"] for res in o["outputs"]
            if (res.get("results") or {}).get("message")]


if __name__ == "__main__":
    if not KEY:
        sys.exit("請在 .env 填 LANGFLOW_API_KEY（Langflow 的 Settings → Langflow API Keys）")
    total = ok = 0
    for stem, cases in CASES.items():
        flow = json.loads((FLOWS / f"{stem}.json").read_text(encoding="utf-8"))
        flow["name"] = f"[check] {flow['name']}"
        fid = call("POST", "/api/v1/flows/", flow)["id"]     # 匯入成新的流程
        try:
            for text, want in cases:
                got = run(fid, text)
                good = got == [want]
                ok += good
                total += 1
                print("✓" if good else "✗", stem, repr(text), "→", got[0] if got else "（沒有輸出）")
        finally:
            call("DELETE", f"/api/v1/flows/{fid}")             # 檢查完就刪掉，不留垃圾
    print(f"{ok}/{total}")
