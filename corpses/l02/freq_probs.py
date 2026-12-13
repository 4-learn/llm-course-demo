"""這具壞了：corpses/l02/freq_probs.py

只壞一個地方。修好後，輸出要和 demo/next-word-frequency/freq_probs.py 一樣。
在 repo 根目錄執行：
    python corpses/l02/freq_probs.py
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
    table[nxt] = 1  # 次數 +1

table = counts[("我", "喜歡")]
total = sum(table.values())             # 這個前文共幾次
print(f"前文：我 喜歡（共 {total} 次）")
for word, n in table.items():           # 次數 ÷ 總次數
    print(f"  {word}：{n} 次，機率 {n / total:.2f}")
print("選機率最高的：" + max(table, key=table.get))
print("沒看過的前文：", counts.get(("他", "喜歡"), "查不到"))
