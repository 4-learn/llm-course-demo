"""basics/b30b_counter_quote.py：最小範例。

新工具：str.startswith（開頭是不是…）、dict.get 拿不到時回 None、
        collections.Counter（自動計數的 dict）
在 repo 根目錄執行：
    python basics/b30b_counter_quote.py
"""

from collections import Counter

pages = {"https://a.org": "報名費用全免。不提供餐點。"}

# 1. startswith：網址是不是 https:// 開頭
print("1.", "https://a.org".startswith("https://"))
print("2.", "".startswith("https://"))

# 2. get 拿不到 → None（不會報錯）
print("3.", pages.get("https://b.org"))

# 3. 原句在不在頁面裡：用 in
page = pages["https://a.org"]
print("4.", "報名費用全免" in page, "提供午餐" in page)

# 4. Counter：每種結果各出現幾次
tally = Counter(["已證實", "待確認", "已證實"])
print("5.", tally["已證實"], tally["不採信"], dict(tally))
