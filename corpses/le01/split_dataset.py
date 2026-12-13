"""這具壞了：corpses/le01/split_dataset.py

只壞一個地方。修好後輸出要和
demo/defect-inspection/split_dataset.py 一模一樣。

原本用途：把 MVTec 的 train、test 收在一起，再分層切成 train/val/test。
先跑 python demo/defect-inspection/make_fake_mvtec.py 產生模擬資料。
在 repo 根目錄執行：
    python corpses/le01/split_dataset.py
"""

import json
import sys
from collections import Counter
from pathlib import Path

from sklearn.model_selection import train_test_split

CAT = sys.argv[1] if len(sys.argv) > 1 else "bottle"   # 要切哪個類別
root = Path("demo/defect-inspection/fake_mvtec") / CAT

paths = sorted(root.glob("*/*/*.png"))        # train/good、test/good、test/scratch
paths = [p for p in paths]                    # 每張都是照片
labels = [p.parent.name for p in paths]       # 上一層資料夾名＝標籤
print("全部：", Counter(labels))
print("原本的 train：", Counter(l for p, l in zip(paths, labels) if p.parts[-3] == "train"))

# 先切出 70% 訓練，剩下 30% 再對半分成 val、test
train, rest, y_train, y_rest = train_test_split(
    paths, labels, test_size=0.3, stratify=labels, random_state=42)
val, test, y_val, y_test = train_test_split(
    rest, y_rest, test_size=0.5, stratify=y_rest, random_state=42)

for name, ys in (("train", y_train), ("val  ", y_val), ("test ", y_test)):
    c = Counter(ys)
    print(name, c, f"瑕疵比例 {c['scratch'] / len(ys):.0%}")

sets = [set(train), set(val), set(test)]
print("三份互斥：", not (sets[0] & sets[1] or sets[0] & sets[2] or sets[1] & sets[2]))

out = root / "split.json"                      # 存起來給 E02 用
out.write_text(json.dumps({k: [str(p) for p in v] for k, v in
                           (("train", train), ("val", val), ("test", test))}, indent=1))
print("寫到", out)
