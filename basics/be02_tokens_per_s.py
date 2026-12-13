"""選修 E02 最小範例：每秒幾個 token、回覆怎麼變成類別、門檻怎麼寫。

數字和回覆抄自 demo/model-pick/compare.py 的雲端對照實跑
（2026-12-13，nvidia/nemotron-3.5-lightning-30b-a3b），不是地端結果。
不連網、只用標準函式庫。在 repo 根目錄執行：
    python basics/be02_tokens_per_s.py
"""

LABELS = ["緊急", "一般", "誤報"]

# 1. tokens/s ＝ 模型吐出幾個 token ÷ 花了幾秒
tokens, seconds = 429, 5.3        # Q02 那一題的實跑紀錄
print("1.", round(tokens / seconds, 1), "tokens/s")

# 2. 回覆是一段文字：剛好含一個類別才算數
for reply in ["一般", "误报", "General", "緊急或一般"]:
    found = [x for x in LABELS if x in reply]  # 有出現的
    got = found[0] if len(found) == 1 else None
    print("2.", repr(reply), "→", got)

# 3. 門檻先寫好，再拿成績來比
score = {"right": 8, "urgent_right": 2}   # 雲端對照的成績
enough = score["right"] >= 10          # 至少對 10 題
no_miss = score["urgent_right"] == 4   # 緊急 4 題全對
ok = enough and no_miss
print("3. 夠用嗎？", ok)
