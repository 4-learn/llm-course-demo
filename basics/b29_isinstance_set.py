"""basics/b29_isinstance_set.py：最小範例。

新工具：
1. isinstance(值, 型別)：檢查「這個值是不是某種型別」，回 True／False
2. set(dict) == {...}：dict 的欄位名「剛好」是這幾個，不多不少
3. and 串起好幾個條件：全部 True 才是 True，遇到第一個 False 就停
在 repo 根目錄執行：
    python basics/b29_isinstance_set.py
"""

args = {"text": "公開說明"}
print("1.", isinstance(args, dict), isinstance("abc", str))
print("2.", isinstance(42, str))          # 數字不是字串

print("3.", set(args))                    # dict → 欄位名的 set
print("4.", set(args) == {"text"})        # 剛好只有 text
extra = {"text": "公開說明", "to": "x@example.com"}
print("5.", set(extra) == {"text"})       # 多一個欄位 → False

# and：前面是 False，後面就不檢查了（所以 42 不會被 len 出錯）
bad = {"text": 42}
print("6.", isinstance(bad["text"], str) and len(bad["text"]) > 0)
