"""產生「假的 MVTec AD」資料夾（模擬資料，給選修 E01–E05 練習用）。

真的 MVTec AD 要另外下載（約 5 GB，授權 CC BY-NC-SA 4.0）。
這支程式用 numpy＋Pillow 畫出同樣結構的小圖：灰色金屬表面，
瑕疵是一到兩條刮痕，並附上瑕疵遮罩（mask）。種子固定，每次結果一樣。

資料夾結構和 MVTec 相同：
    fake_mvtec/bottle/train/good/000.png          訓練集：只有正常品
    fake_mvtec/bottle/test/good/000.png           測試集：正常品
    fake_mvtec/bottle/test/scratch/000.png        測試集：瑕疵品
    fake_mvtec/bottle/ground_truth/scratch/000_mask.png   瑕疵遮罩

在 repo 根目錄執行：
    python demo/defect-inspection/make_fake_mvtec.py
"""

from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

ROOT = Path("demo/defect-inspection/fake_mvtec")
SIZE = 256
# 類別: (train/good 張數, test/good 張數, test/scratch 張數)
PLAN = {"bottle": (60, 15, 30), "capsule": (40, 10, 12)}


def surface(rng, kind):
    """畫一張正常品：有紋路和雜訊的灰色表面。"""
    y, x = np.mgrid[0:SIZE, 0:SIZE]
    base = 120 + 25 * np.sin(x / rng.uniform(9, 14))          # 拉絲紋路
    if kind == "capsule":
        base = 150 + 30 * np.cos(y / 40.0)                     # 膠囊的弧面亮暗
    r = np.hypot(x - SIZE / 2, y - SIZE / 2)
    base = base - 0.25 * np.clip(r - 90, 0, None)              # 邊緣變暗
    img = base + rng.normal(0, 6, (SIZE, SIZE))
    return np.clip(img, 0, 255).astype(np.uint8)


def add_scratches(rng, img, n):
    """加 n 條刮痕；回傳 (有刮痕的圖, 遮罩)。"""
    pic = Image.fromarray(img).convert("RGB")
    mask = Image.new("L", (SIZE, SIZE), 0)
    dp, dm = ImageDraw.Draw(pic), ImageDraw.Draw(mask)
    centers = [(70, 80), (180, 170)] if n == 2 else [(128, 128)]
    for cx, cy in centers:
        cx += int(rng.integers(-30, 31)); cy += int(rng.integers(-30, 31))
        ang = rng.uniform(0, np.pi); half = rng.uniform(15, 35)
        dx, dy = half * np.cos(ang), half * np.sin(ang)
        p0, p1 = (cx - dx, cy - dy), (cx + dx, cy + dy)
        width = int(rng.integers(3, 6))
        dp.line([p0, p1], fill=(235, 235, 235), width=width)
        dm.line([p0, p1], fill=255, width=width + 4)
    return pic, mask


def main():
    rng = np.random.default_rng(2027)
    for cat, (n_train, n_good, n_bad) in PLAN.items():
        for sub, n in (("train/good", n_train), ("test/good", n_good)):
            folder = ROOT / cat / sub
            folder.mkdir(parents=True, exist_ok=True)
            for i in range(n):
                Image.fromarray(surface(rng, cat)).convert("RGB").save(folder / f"{i:03d}.png")
        bad = ROOT / cat / "test/scratch"; gt = ROOT / cat / "ground_truth/scratch"
        bad.mkdir(parents=True, exist_ok=True); gt.mkdir(parents=True, exist_ok=True)
        for i in range(n_bad):
            n = 2 if i % 4 == 3 else 1                       # 每 4 張有 1 張兩條刮痕
            pic, mask = add_scratches(rng, surface(rng, cat), n)
            pic.save(bad / f"{i:03d}.png"); mask.save(gt / f"{i:03d}_mask.png")
        print(f"{cat}: train/good {n_train}、test/good {n_good}、test/scratch {n_bad}")
    print("寫到", ROOT)


if __name__ == "__main__":
    main()
