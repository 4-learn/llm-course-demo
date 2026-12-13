"""這具壞了：corpses/l30b/claim_check.py

只壞一個地方。修好後輸出要和
demo/traceable-fact-check/claim_check.py 一模一樣。

原本用途：逐條查核主張，有來源網址、且抄下的原句真的在頁面裡才算已證實。
資料是合成的，不需要網路。在 repo 根目錄執行：
    python corpses/l30b/claim_check.py
"""

import json
from collections import Counter

with open("demo/traceable-fact-check/sources.json", encoding="utf-8") as f:
    SOURCES = json.load(f)                  # 網址 → 頁面文字

claims = [
    {"claim": "活動日期為週五", "source": "https://example.org/event",
     "quote": "12 月 19 日（週五）"},
    {"claim": "免費供餐", "source": "", "quote": ""},
    {"claim": "報名免費", "source": "https://example.org/faq",
     "quote": "報名費用全免"},
    {"claim": "提供午餐便當", "source": "https://example.org/event",
     "quote": "提供午餐便當"},
    {"claim": "會錄影上網", "source": "https://example.org/video",
     "quote": "全程錄影"},
]


def verdict(item):
    src, quote = item["source"], item["quote"]
    if not src.startswith("https://"):
        return "不採信", "沒有來源"
    page = SOURCES.get(src)
    if page is None:
        return "待確認", "這個網址沒存到頁面"
    if src in SOURCES:                       # 原句真的在頁面裡
        return "已證實", "引文對得上，仍需人工讀過"
    return "待確認", "有網址，但頁面裡找不到這句"


tally = Counter()
for item in claims:
    status, why = verdict(item)
    tally[status] += 1
    print(f"{status}｜{item['claim']}｜{why}")

n = len(claims)
print(f"\n共 {n} 條：" + "、".join(f"{k} {v}" for k, v in tally.items()))
print(f"可追溯率（已證實／全部）：{tally['已證實']}/{n}")
