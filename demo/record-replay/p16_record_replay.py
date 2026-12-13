"""選修 E16：先錄下來，再用同一段影片重播，結果才能比。

【模擬】沒有 ESP32-CAM：鏡頭用 fake_cam.py（合成畫面，曝光與雜訊每次不同）。
偵測器 detect() 也是模擬：最亮處比背景亮多少，超過門檻就算「有刮痕」。
需要 opencv-python-headless、numpy（見 demo/defect-inspection/requirements.txt）。
在 repo 根目錄執行：
    python demo/record-replay/p16_record_replay.py live      # 直接看鏡頭跑兩次
    python demo/record-replay/p16_record_replay.py record    # 錄一段到 my_clip.mp4
    python demo/record-replay/p16_record_replay.py replay    # 同一段影片跑兩次
    python demo/record-replay/p16_record_replay.py replay demo/record-replay/my_clip.mp4
replay 預設讀 clip.mp4（2026-12-13 用 record 錄好、附在 repo 的那一段）。
"""

import sys

import cv2
import numpy as np

sys.path.insert(0, "demo/record-replay")
from fake_cam import H, W, frames  # noqa: E402

TH = 55                                  # 門檻：比背景亮 55 以上算有刮痕
CLIP = "demo/record-replay/clip.mp4"


def detect(frame):
    """【模擬模型】最亮處比背景（中位數）亮多少，>= TH 就算有刮痕。"""
    gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
    smooth = cv2.GaussianBlur(gray, (5, 5), 0).astype(int)
    return (smooth.max() - int(np.median(smooth))) >= TH


def run_live():
    """直接看鏡頭：每張當場判斷，沒有存下來。"""
    return "".join("Y" if detect(f) else "." for f, _ in frames())


def record(path):
    """把鏡頭的 25 張寫進 mp4，順便把正確答案存成文字檔。"""
    fourcc = cv2.VideoWriter_fourcc(*"mp4v")          # mp4 的編碼方式
    out = cv2.VideoWriter(path, fourcc, 5, (W, H))    # 每秒 5 張，(寬, 高)
    truth = ""
    for frame, has_scratch in frames():
        out.write(frame)                              # 一張一張寫進去
        truth += "Y" if has_scratch else "."
    out.release()                                     # 一定要關，檔案才完整
    with open(path.replace(".mp4", "_labels.txt"), "w") as f:
        f.write(truth + "\n")
    return truth


def run_once(path):
    """從頭讀一次影片檔，每張判斷一次。"""
    cap = cv2.VideoCapture(path)          # 每輪重新打開：從第 1 張開始
    marks = ""
    while True:
        ok, frame = cap.read()            # 讀下一張；讀完了 ok 是 False
        if not ok:
            break
        marks += "Y" if detect(frame) else "."
    cap.release()
    return marks


def main():
    mode = sys.argv[1] if len(sys.argv) > 1 else "replay"
    if mode == "live":
        a, b = run_live(), run_live()
        print("live 1:", a)
        print("live 2:", b)
        print("identical:", a == b)
    elif mode == "record":
        path = sys.argv[2] if len(sys.argv) > 2 else "demo/record-replay/my_clip.mp4"
        truth = record(path)
        print("錄好了:", path, len(truth), "張")
        print("答案  :", truth)
    else:
        path = sys.argv[2] if len(sys.argv) > 2 else CLIP
        a, b = run_once(path), run_once(path)
        print("run 1:", a)
        print("run 2:", b)
        print("identical:", a == b)
        if a != b:  # 不同時列出是哪幾張
            print("不同的影格:", [i for i in range(max(len(a), len(b)))
                                  if a[i:i + 1] != b[i:i + 1]])


if __name__ == "__main__":
    main()
