"""basics/b23_split_join.py：最小範例。

新工具：str.split()（不給參數：用任何空白切開）、" ".join(...)（用空格黏回去）
在 repo 根目錄執行：
    python basics/b23_split_join.py
"""
# 前後有空格，中間有 Tab，結尾有全形空格
text = "  想辦理\t退貨　 "

# 1. split()：不給參數時，任何空白都當刀口，空的部分自動丟掉
parts = text.split()
print("1.", parts)

# 2. " ".join(清單)：用一個半形空格把清單黏成一個字串
print("2.", repr(" ".join(parts)))

# 3. 只有空白的字串：切完是空清單，黏回去是空字串
print("3.", "   ".split(), repr(" ".join("   ".split())))

# 4. 空字串在 if 裡當 False：拿來判斷「沒輸入」
print("4.", bool(""), bool("你好"))
