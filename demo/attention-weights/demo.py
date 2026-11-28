"""Self-attention 示意：把相關分數換成加起來是 1 的權重。

分數是教學用的手寫數字，不是模型實測值。真正的模型會從每個 token 的
向量算出分數，再依權重混合各位置的資訊；這裡只示範「分數 → 權重」。
"""

import math

# 處理「拿了」時，前文各詞的相關分數（教學用數字）
scores = {"出門": 0.5, "下雨": 2.0, "我": 0.3, "拿了": 1.0}

total = sum(math.exp(s) for s in scores.values())
weights = {w: math.exp(s) / total for w, s in scores.items()}

for word, w in sorted(weights.items(), key=lambda x: -x[1]):
    print(f"{word}\t{w:.2f}\t" + "█" * round(w * 20))
