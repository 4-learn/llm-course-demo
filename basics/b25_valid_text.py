"""basics/b25_valid_text.py：最小範例。

新工具：isinstance（檢查型別）、.strip()（去掉前後空白）、
空字串在 if 裡當作「假」、tuple 拆成兩個變數
在 repo 根目錄執行：
    python basics/b25_valid_text.py
"""

# 1. isinstance(值, 型別)：是不是這種型別
print("1.", isinstance("摘要", str))  # True
print("1.", isinstance(None, str))    # False

# 2. .strip() 去前後空白；只有空白 → 變成 ""
print("2.", repr("   ".strip()))  # repr 會印出引號

# 3. 在 if 裡，"" 算假；"   " 有空白，算真！
print("3.", bool(""), bool("   "))

# 4. 兩個條件都要成立，才算有效
for x in ("摘要", "   ", None):
    ok = isinstance(x, str) and x.strip() != ""
    print("4.", repr(x), ok)

# 5. tuple 拆成兩個變數
route, text = ("A", "摘要")
print("5.", route, text)
