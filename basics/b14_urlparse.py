"""basics/b14_urlparse.py：最小範例。

新工具：urllib.parse.urlparse（把網址拆成幾個欄位）
只拆字串，不會連線。在 repo 根目錄執行：
    python basics/b14_urlparse.py
"""

from urllib.parse import urlparse  # 標準函式庫，不用安裝

parts = urlparse("http://127.0.0.1:11434/api/chat")
print("1.", parts.scheme)    # 協定：http
print("2.", parts.hostname)  # 主機：127.0.0.1
print("3.", parts.port)      # 連接埠：11434（是 int）
print("4.", parts.path)      # 路徑：/api/chat

# 少了 http:// 就拆不出主機
print("5.", urlparse("127.0.0.1:11434").hostname)  # None

# in 集合：主機在不在「本機名單」裡
LOCAL = {"127.0.0.1", "localhost", "::1"}
print("6.", parts.hostname in LOCAL)  # True
