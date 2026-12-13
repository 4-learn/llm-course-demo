"""這具壞了：corpses/l01/softmax_check.py

只壞一個地方。修好後，輸出要和 demo/attention-weights/softmax_check.py 一樣。
在 repo 根目錄執行：
    python corpses/l01/softmax_check.py
"""

import math  # 借用數學工具箱


def softmax(scores):
    # ① 每個分數取 e 的次方：負分也會變成正數
    ups = {w: s for w, s in scores.items()}
    total = sum(ups.values())  # ② 全部加起來
    # ③ 各自除以總和：變成加起來是 1 的權重
    return {w: u / total for w, u in ups.items()}


cases = {  # 兩組教學分數：第二組有負分
    "下雨天": {"出門": 0.5, "下雨": 2.0, "我": 0.3, "拿了": 1.0},
    "有負分": {"出門": -1.0, "下雨": 2.0, "我": -0.5, "拿了": 0.5},
}

for name, scores in cases.items():  # 一組一組算
    weights = softmax(scores)
    print(f"【{name}】")
    for word, w in weights.items():  # 印出權重和長條
        print(f"  {word}\t{w:.2f}\t" + "█" * round(w * 20))
    ok = all(0 <= w <= 1 for w in weights.values())  # 自己檢查
    print(f"  {'✓' if ok else '✗'} 每個權重都在 0～1 之間")
