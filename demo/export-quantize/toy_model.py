"""選修 E13：「模擬」的小模型與資料（export_int8.py、compare.py 共用）。

這台教學機沒有 GPU、沒有 OpenVINO，所以不真的匯出 YOLO。
改用純 Python 做一個很小的「瑕疵判斷器」，示範量化的概念：
  - 圖片：8×8＝64 格灰階（0～1），用固定亂數種子產生，全部是「模擬」。
  - 有瑕疵的圖：某個 3×3 區塊特別亮。
  - 模型：64 個權重＋1 個 bias；分數 = sigmoid(加權總和)，>= 門檻判瑕疵。
  - 第 0 個權重故意特別大（45.0）：真實模型也常有少數「離群值」。
本檔不用直接執行；被同資料夾的其他程式 import。
"""

import math
import random

N_PIXELS = 64                 # 8×8 圖片攤平成 64 格
BIAS = -9.0


def make_weights(seed=13):
    """產生 64 個 float 權重（模擬「訓練好的」模型）。"""
    rng = random.Random(seed)
    weights = [rng.uniform(0.2, 0.4) for _ in range(N_PIXELS)]
    weights[0] = 45.0         # 離群值：其他權重都在 0.2～0.4
    return weights


def make_images(n, seed):
    """產生 n 張模擬圖：偶數張瑕疵（label 1）、奇數張良品（label 0）。"""
    rng = random.Random(seed)
    images, labels = [], []
    for i in range(n):
        label = 1 if i % 2 == 0 else 0
        px = [min(1.0, max(0.0, rng.gauss(0.45, 0.12)))
              for _ in range(N_PIXELS)]
        px[0] = 0.0           # 第 0 格是黑邊，平常都是 0
        if label == 1:        # 瑕疵：隨機一個 3×3 區塊變亮
            r, c = rng.randint(1, 5), rng.randint(1, 5)
            bright = rng.uniform(0.15, 0.55)
            for dr in range(3):
                for dc in range(3):
                    k = (r + dr) * 8 + (c + dc)
                    px[k] = min(1.0, px[k] + bright)
        images.append(px)
        labels.append(label)
    return images, labels


def score(weights, pixels):
    """模型分數：加權總和 → sigmoid 壓到 0～1。"""
    z = sum(w * x for w, x in zip(weights, pixels)) + BIAS
    return 1 / (1 + math.exp(-z))


def accuracy(scores, labels, th):
    """門檻 th：分數 >= th 判瑕疵；回傳答對幾張。"""
    return sum((s >= th) == (y == 1) for s, y in zip(scores, labels))
