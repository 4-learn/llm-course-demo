"""頻率表：數「前文後面接過什麼」，再換成機率（玩具，不是 LLM）。

例句用空格切詞，是給人看的玩具切法，不是真的 tokenizer。
在 repo 根目錄執行：
    python demo/next-word-frequency/freq_probs.py
"""

sentences = ["我 喜歡 蘋果", "我 喜歡 香蕉", "我 喜歡 蘋果",
             "你 喜歡 葡萄", "我 討厭 香菜"]  # 玩具資料
counts = {}  # (前文兩個詞) → {下一個詞: 次數}

for sentence in sentences:
    words = sentence.split()            # 用空格切成 list
    context = (words[0], words[1])      # 前兩個詞當前文
    nxt = words[2]                      # 第三個詞是答案
    counts.setdefault(context, {})      # 第一次見到放空 dict
    table = counts[context]
    table[nxt] = table.get(nxt, 0) + 1  # 次數 +1

table = counts[("我", "喜歡")]
total = sum(table.values())             # 這個前文共幾次
print(f"前文：我 喜歡（共 {total} 次）")
for word, n in table.items():           # 次數 ÷ 總次數
    print(f"  {word}：{n} 次，機率 {n / total:.2f}")
print("選機率最高的：" + max(table, key=table.get))
print("沒看過的前文：", counts.get(("他", "喜歡"), "查不到"))
