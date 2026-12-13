"""corpses/le16：重播比較「改之前、改之後」——但第二次重播怪怪的。

【模擬】影片是 demo/record-replay/clip.mp4（合成畫面），答案在 clip_labels.txt。
每個版本都要「同一段影片跑兩次」，兩次結果應該相同。
這支只壞一個地方。修好後輸出要和
    python demo/record-replay/compare_fix.py
逐字相同。在 repo 根目錄執行：
    python corpses/le16/compare_fix.py
"""

import cv2
import numpy as np

CLIP = "demo/record-replay/clip.mp4"


def detect(frame):
    """改之前：最亮處比背景亮 55 以上算有刮痕。"""
    gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
    smooth = cv2.GaussianBlur(gray, (5, 5), 0).astype(int)
    return (smooth.max() - int(np.median(smooth))) >= 55


def detect_ratio(frame):
    """改之後：最亮處比背景亮幾成；>= 0.4（四成）就算有刮痕。"""
    gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
    smooth = cv2.GaussianBlur(gray, (5, 5), 0).astype(int)
    bg = int(np.median(smooth))
    return (smooth.max() - bg) / bg >= 0.4


def replay(cap, fn):
    """從 cap 一張一張讀，每張用 fn 判斷，回傳一串 Y／.。"""
    marks = ""
    while True:
        ok, frame = cap.read()
        if not ok:
            break
        marks += "Y" if fn(frame) else "."
    return marks


def score(marks, truth):
    """和正確答案逐張比：答對幾張。"""
    return sum(m == t for m, t in zip(marks, truth))


with open(CLIP.replace(".mp4", "_labels.txt")) as f:
    truth = f.read().strip()
print("答案  :", truth)
for name, fn in [("改之前", detect), ("改之後", detect_ratio)]:
    cap = cv2.VideoCapture(CLIP)
    a, b = replay(cap, fn), replay(cap, fn)          # 每個版本跑兩次
    print(f"{name}: {a}  答對 {score(a, truth)}/{len(truth)}"
          f"  兩次相同 {a == b}")
