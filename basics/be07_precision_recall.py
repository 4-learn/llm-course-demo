"""選修 E07 最小範例：同一組分數，門檻一動，precision 和 recall 就跟著動。

10 張圖的「模擬」分數，label 1＝真的有瑕疵、0＝良品。
分數 >= 門檻就算「判成瑕疵」。只用標準函式庫。
在 repo 根目錄執行：
    python basics/be07_precision_recall.py
"""

labels = [1, 1, 1, 1, 0, 1, 0, 0, 0, 0]  # 正確答案
scores = [0.95, 0.80, 0.62, 0.40, 0.55,
          0.30, 0.25, 0.20, 0.10, 0.05]  # 模型給的分數
pairs = list(zip(labels, scores))        # (答案, 分數) 配對

for th in [0.7, 0.5, 0.3]:
    # 判成瑕疵（s >= th）而且真的是瑕疵 → 抓對
    tp = sum(1 for y, s in pairs if s >= th and y == 1)
    # 判成瑕疵的總張數
    caught = sum(1 for s in scores if s >= th)
    precision = tp / caught       # 抓到的裡面，幾成是真的
    recall = tp / sum(labels)     # 真瑕疵裡，抓到幾成
    print(f"門檻 {th}: 抓 {caught} 張，對 {tp} 張，"
          f"precision {precision:.2f}，"
          f"recall {recall:.2f}，漏檢 {1 - recall:.0%}")
