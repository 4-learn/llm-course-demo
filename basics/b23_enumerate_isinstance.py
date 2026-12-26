"""basics/b23_enumerate_isinstance.py：最小範例。

新工具：enumerate(清單, start=1)（邊數邊編號）、isinstance(值, 型別)（檢查型別）、
all()（全部都是 True 才是 True）。
在 repo 根目錄執行：
    python basics/b23_enumerate_isinstance.py
"""

items = ["交通方式？", "夜市？"]

# 1. enumerate：一次拿到「第幾個」和「內容」；start=1 從 1 開始數
for i, text in enumerate(items, start=1):
    print("1.", i, text)

# 2. isinstance：這個值是不是文字（str）？
print("2.", isinstance("夜市？", str), isinstance(3, str))

# 3. all()：每一個都是 True 才是 True（括號裡的寫法照抄就好）
print("3.", all(isinstance(x, str) for x in items))
print("4.", all(isinstance(x, str) for x in ["夜市？", 3]))

# 4. 空清單在 if 裡當成 False
print("5.", "有東西" if [] else "空的")
