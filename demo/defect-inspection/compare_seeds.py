"""選修 E01：分層（stratify）和不分層，換 10 個種子比一比。

同一批資料（合併後的 bottle：good 75、scratch 30），
切出 15% 當 test，看 test 裡分到幾張瑕疵。不分層時張數忽高忽低；
分層時每次都差不多。模擬資料，先跑 make_fake_mvtec.py。
在 repo 根目錄執行：
    python demo/defect-inspection/compare_seeds.py
"""

from pathlib import Path

from sklearn.model_selection import train_test_split

root = Path("demo/defect-inspection/fake_mvtec/bottle")
paths = [p for p in sorted(root.glob("*/*/*.png"))
         if p.parts[-3] != "ground_truth"]          # 遮罩不是照片
labels = [p.parent.name for p in paths]             # 資料夾名＝標籤


def test_scratch(seed, strat):
    """照 split_dataset.py 的切法，回傳 test 裡的瑕疵張數。"""
    _, rest, _, y_rest = train_test_split(
        paths, labels, test_size=0.3, random_state=seed,
        stratify=labels if strat else None)
    _, _, _, y_test = train_test_split(
        rest, y_rest, test_size=0.5, random_state=seed,
        stratify=y_rest if strat else None)
    return y_test.count("scratch"), len(y_test)


for name, strat in (("不分層", False), ("分層　", True)):
    counts = [test_scratch(seed, strat) for seed in range(10)]
    print(name, "test 瑕疵張數（種子 0–9）：",
          " ".join(str(c) for c, n in counts), f"／每份 {counts[0][1]} 張")
