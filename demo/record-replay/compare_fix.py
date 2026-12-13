"""選修 E16 workshop：用重播比較「改之前、改之後」，數字有沒有變好？

【模擬】影片是 clip.mp4（fake_cam.py 合成畫面錄成的），答案在 clip_labels.txt。
改之前：detect()，固定門檻「比背景亮 55」→ 畫面一暗，刮痕也跟著暗，就漏掉。
改之後：detect_ratio()，看「比背景亮幾成」→ 整張一起變暗，比例不變。
兩個版本讀的是同一段影片的同一批影格，所以差別只來自程式。
在 repo 根目錄執行：
    python demo/record-replay/compare_fix.py
"""

import sys

import cv2
import numpy as np

sys.path.insert(0, "demo/record-replay")
from p16_record_replay import CLIP, detect  # noqa: E402


def detect_ratio(frame):
    """改之後：最亮處比背景亮幾成；>= 0.4（四成）就算有刮痕。"""
    gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
    smooth = cv2.GaussianBlur(gray, (5, 5), 0).astype(int)
    bg = int(np.median(smooth))                  # 背景亮度
    return (smooth.max() - bg) / bg >= 0.4


def replay(path, fn):
    """讀一次影片，每張用 fn 判斷，回傳一串 Y／.。"""
    cap = cv2.VideoCapture(path)
    marks = ""
    while True:
        ok, frame = cap.read()
        if not ok:
            break
        marks += "Y" if fn(frame) else "."
    cap.release()
    return marks


def score(marks, truth):
    """和正確答案逐張比：答對幾張。"""
    return sum(m == t for m, t in zip(marks, truth))


with open(CLIP.replace(".mp4", "_labels.txt")) as f:
    truth = f.read().strip()
print("答案  :", truth)
for name, fn in [("改之前", detect), ("改之後", detect_ratio)]:
    a, b = replay(CLIP, fn), replay(CLIP, fn)        # 每個版本跑兩次
    print(f"{name}: {a}  答對 {score(a, truth)}/{len(truth)}"
          f"  兩次相同 {a == b}")
