"""選修 E03 最小範例：YOLO 的框是「三條對齊的 list」，用同一個索引取。

不用裝 ultralytics：這裡用普通 list 模擬 results[0].boxes 的
.conf（信心度）、.cls（類別編號）、.xyxy（框的左上、右下座標）。
在 repo 根目錄執行：
    python basics/be03_best_box.py
"""

# 模擬一張圖的 3 個框：第 i 格都在講第 i 個框
conf = [0.12, 0.87, 0.30]                 # 信心度 0～1
cls = [0, 0, 0]                           # 類別編號；xyxy＝左上、右下
xyxy = [[10, 20, 50, 60], [90, 80, 140, 120], [5, 5, 30, 30]]
names = {0: "scratch"}                    # 編號 → 名字

# 1. max 找最大值，index 找它在第幾格
best = conf.index(max(conf))
print("1. 最高分在第", best, "格")

# 2. 用同一個 best 取三樣東西
print("2.", names[cls[best]], conf[best], xyxy[best])

# 3. 門檻：只留 conf >= 0.5 的格子
keep = [i for i in range(len(conf)) if conf[i] >= 0.5]
print("3. 留下第", keep, "格")

# 4. 沒有框是空 list：先檢查，不能直接 max
empty = []                                # 正常品常常一個框都沒有
print("4.", "沒有偵測" if len(empty) == 0 else max(empty))
