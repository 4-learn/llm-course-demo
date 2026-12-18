"""選修 E12：分流規則（Python 版）——每一筆請求該走「地端」還是「雲端」。

規則由上往下比，第一個成立就決定（和 Langflow 的 If-Else 一樣）：
  1. 有附圖片        → 地端（照片不出廠）
  2. 文字裡有個資    → 地端（這裡只示範手機號碼）
  3. 有急件關鍵字    → 地端（要秒回、網路斷了也要能用）
  4. 彙整／不急      → 雲端（大模型慢慢想、寫報告）
  5. 都沒命中        → 地端（沒把握就不送出去）
資料：requests.jsonl 是 8 筆合成請求（【模擬】，不是真的產線資料）。
只用標準函式庫。在 repo 根目錄執行：
    python demo/cloud-local-split/route.py
"""

import json
import re
from pathlib import Path

HERE = Path(__file__).parent
PHONE = r"09\d{2}-?\d{3}-?\d{3}"                 # 手機號碼
URGENT = ["馬上", "立刻", "停線", "緊急"]         # 急件
LATER = ["彙整", "週報", "趨勢", "排程", "不急"]  # 長期、不急

RULES = [  # (規則名稱, 檢查函式, 走哪裡)：越前面越優先
    ("有圖片", lambda r: bool(r.get("images", [])), "local"),
    ("有個資", lambda r: re.search(PHONE, r["text"]) is not None, "local"),
    ("急件", lambda r: any(w in r["text"] for w in URGENT), "local"),
    ("彙整不急", lambda r: any(w in r["text"] for w in LATER), "cloud"),
]


def route(req):
    """回傳 (走哪裡, 命中的規則)。"""
    for name, hit, to in RULES:
        if hit(req):                  # 第一個成立的就決定
            return to, name
    return "local", "沒命中"           # 後備：不送出去


def load_requests():
    with open(HERE / "requests.jsonl", encoding="utf-8") as f:
        return [json.loads(line) for line in f if line.strip()]


def safety(reqs, decide):
    """送雲端的，不可以帶圖片或個資。回傳違規的 id。"""
    return [r["id"] for r in reqs if decide(r) == "cloud"
            and (r.get("images") or re.search(PHONE, r["text"]))]


if __name__ == "__main__":
    reqs = load_requests()
    print("【模擬】8 筆合成請求（requests.jsonl）")
    for r in reqs:
        to, why = route(r)
        where = "地端" if to == "local" else "雲端"
        print(f"{r['id']} → {where}（{why}）｜{r['text'][:16]}")
    cloud = [r["id"] for r in reqs if route(r)[0] == "cloud"]
    print(f"地端 {len(reqs) - len(cloud)} 筆、雲端 {len(cloud)} 筆 {cloud}")
    bad = safety(reqs, lambda r: route(r)[0])
    print("安全檢查：", "✓ 送雲端的都沒有圖片和個資" if not bad else f"✗ {bad}")
