"""選修 E15：同一個「模型」、同一條門檻，換了拍攝條件，正確率掉多少？

【模擬】這台機器沒有 ESP32-CAM、沒有 YOLO 權重、沒有 MVTec：
  圖：demo/defect-inspection/fake_mvtec/bottle/test 的合成圖（good 12 張＋scratch 12 張）
  模型：detect_score() 用 numpy 量「最亮的刮痕比背景亮多少」，代替 YOLO 的信心度
  拍攝條件：用 OpenCV 把原圖弄暗、弄糊、縮小、壓縮，模擬「換了鏡頭」
沒有真的重拍；ESP32-CAM 重拍的那一列要上課時用真機補（待測）。
每張圖用檔名當來源 ID，標註（good／scratch）從資料夾名讀，降質後仍配對原標註。
需要 opencv-python-headless、numpy（見 demo/defect-inspection/requirements.txt）。
在 repo 根目錄執行：
    python demo/data-drift/p15_drift.py
    python demo/data-drift/p15_drift.py 40     # 換一條門檻再比一次
"""

import sys
from pathlib import Path

import cv2
import numpy as np

ROOT = Path("demo/defect-inspection/fake_mvtec/bottle/test")
TH = 70  # 在原圖上選的門檻：良品最高 38、瑕疵最低 106，取中間附近
if len(sys.argv) > 1:
    TH = int(sys.argv[1])  # 命令列給了數字，就改用那條門檻


def load_items():
    """回傳 [(來源 ID, 標註, 灰階圖), ...]，good、scratch 各 12 張。"""
    items = []
    for label in ["good", "scratch"]:
        for path in sorted((ROOT / label).glob("*.png"))[:12]:
            img = cv2.imread(str(path), cv2.IMREAD_GRAYSCALE)
            items.append((f"{label}/{path.name}", label, img))
    return items


def jpeg(img, quality):
    """壓成 JPEG 再解回來；quality 越小越糊、檔案越小。"""
    ok, buf = cv2.imencode(".jpg", img, [cv2.IMWRITE_JPEG_QUALITY, quality])
    return cv2.imdecode(buf, cv2.IMREAD_GRAYSCALE)


def degrade(img, cond):
    """依拍攝條件把原圖變差（全部是模擬）。"""
    if cond == "low_res":    # 縮到 32×32 再放大回 256×256
        small = cv2.resize(img, (32, 32), interpolation=cv2.INTER_AREA)
        return cv2.resize(small, (256, 256))
    if cond == "low_light":  # 每個像素 × 0.4：暗光
        return cv2.convertScaleAbs(img, alpha=0.4, beta=0)
    if cond == "blur":       # 15×15 高斯模糊：對焦不準
        return cv2.GaussianBlur(img, (15, 15), 0)
    if cond == "jpeg":       # 品質 10 的 JPEG
        return jpeg(img, 10)
    if cond == "esp32_like":  # 解析度減半＋偏暗＋品質 20 的 JPEG
        x = cv2.resize(img, (128, 128), interpolation=cv2.INTER_AREA)
        x = cv2.resize(x, (256, 256))
        x = cv2.convertScaleAbs(x, alpha=0.7, beta=0)
        return jpeg(x, 20)
    return img               # original：不動


def detect_score(img):
    """【模擬模型】最亮處比背景（中位數）亮多少；越大越像刮痕。"""
    smooth = cv2.GaussianBlur(img, (3, 3), 0).astype(int)
    return int((smooth - np.median(smooth)).max())


def main():
    items = load_items()
    print("門檻", TH)
    conds = ["original", "esp32_like", "low_light", "blur", "low_res", "jpeg"]
    for cond in conds:
        right, missed, false_alarm = 0, 0, 0
        for src_id, label, img in items:
            pred = "scratch" if detect_score(degrade(img, cond)) >= TH else "good"
            right += pred == label
            missed += label == "scratch" and pred == "good"
            false_alarm += label == "good" and pred == "scratch"
        print(f"{cond:<11} accuracy {right:>2}/{len(items)}"
              f"  漏檢 {missed:>2}  誤報 {false_alarm}")
    print("esp32_cam   accuracy 待測（要用真機重拍印出的圖）")


if __name__ == "__main__":
    main()
