"""basics/b26_type_escape.py：最小範例。

新工具：type(x) is int（型別要「剛好是」int）、html.escape（把 < > & 變成安全文字）、
dict 的 in（檢查欄位在不在）。
在 repo 根目錄執行：
    python basics/b26_type_escape.py
"""
import html

# 1. 數字和「看起來像數字的文字」不一樣
print("1.", type(180).__name__, type("180").__name__)

# 2. True 也被當成 int！isinstance 擋不住，type() is 才擋得住
print("2.", isinstance(True, int), type(True) is int)

# 3. 欄位在不在：用 in 檢查 dict 的鍵
record = {"name": "林同學", "amount": 180}
print("3.", "status" in record, "name" in record)

# 4. html.escape：要放進網頁前，把 < > 變成 &lt; &gt;
print("4.", html.escape("<b>林同學</b>"))
