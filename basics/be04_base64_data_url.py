"""選修 E04 最小範例：位元組 → base64 文字 → data URL → image_url 訊息。

不需要 .env，也不會連網：只示範「圖片怎麼變成能放進 JSON 的文字」。
在 repo 根目錄執行：
    python basics/be04_base64_data_url.py
"""

import base64

# 1. 圖檔是一串位元組（bytes）；PNG 固定這 8 個開頭
raw = b"\x89PNG\r\n\x1a\n"
print("1.", raw, len(raw), "個位元組")

# 2. b64encode：位元組 → 英數和 +/= 組成的文字
b64 = base64.b64encode(raw).decode()   # 再轉成 str
print("2.", b64, len(b64), "個字")

# 3. 前面加上「這是什麼檔」，就是 data URL
url = "data:image/png;base64," + b64
print("3.", url)

# 4. OpenAI 相容 API 的訊息格式（照抄就好）
content = [
    {"type": "text", "text": "有沒有瑕疵？"},
    {"type": "image_url", "image_url": {"url": url}},
]
print("4.", [part["type"] for part in content])

# 5. 反過來解碼，拿回一模一樣的位元組
print("5.", base64.b64decode(b64) == raw)
