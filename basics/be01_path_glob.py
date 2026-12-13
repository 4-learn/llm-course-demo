"""選修 E01 最小範例：用 pathlib 走資料夾，從路徑取出標籤。

先跑 python demo/defect-inspection/make_fake_mvtec.py 產生模擬資料。
在 repo 根目錄執行：
    python basics/be01_path_glob.py
"""

from collections import Counter
from pathlib import Path

root = Path("demo/defect-inspection/fake_mvtec/bottle")  # 一個類別的資料夾

# 1. glob：照「樣式」找檔案；* 代表任何名字
paths = sorted(root.glob("*/*/*.png"))   # 第一層/第二層/檔名.png
print("找到", len(paths), "張")

# 2. 一條路徑拆成一段一段：.parts 是 tuple
p = paths[0]
print(p.parts[-3:])                     # 最後三段
print("標籤:", p.parent.name)           # 上一層資料夾名就是標籤

# 3. 每張都取標籤，用 Counter 數
labels = [p.parent.name for p in paths]
print(Counter(labels))
