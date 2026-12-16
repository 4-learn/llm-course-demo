"""選修 E16：用「模擬」偵測結果比較不同 N 的誤報與延遲。

沒有相機、沒有模型：程式自己造 60 張影格（假設每秒 10 張），
第 20–39 張「真的有人」，偵測器隨機出錯（seed 固定，每次一樣）。
只用標準函式庫。在 repo 根目錄執行：
    python demo/debounce/simulate_noise.py
"""

import random
from collections import deque

random.seed(17)                       # 固定亂數，每次都一樣
TRUTH = [20 <= i < 40 for i in range(60)]  # 20–39 張有人
hits = []
for t in TRUTH:
    r = random.random()
    hits.append(r > 0.15 if t else r < 0.10)  # 會漏看/誤判

print("truth :", "".join("Y" if t else "." for t in TRUTH))
print("frames:", "".join("Y" if h else "." for h in hits))

for n in [1, 2, 3, 5]:
    window, fired = deque(maxlen=n), []
    for h in hits:
        window.append(h)
        fired.append(len(window) == n and all(window))
    pairs = list(zip(fired, TRUTH))
    false_alarm = sum(f and not t for f, t in pairs)  # 誤報
    first = next(i for i, (f, t) in enumerate(pairs)
                 if f and t)          # 有人後第一次觸發
    print(f"N={n} events:", "".join(".!"[f] for f in fired))
    delay = (first - 20) * 100            # 每張 100 ms
    print(f"    沒人卻觸發 {false_alarm} 張｜延遲 {delay} ms")
