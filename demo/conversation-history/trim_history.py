"""對話記憶：只保留最後 n 則，檢查留下幾筆、還看不看得到原話（離線，不需要 .env）。

在 repo 根目錄執行：
    python demo/conversation-history/trim_history.py
"""


def keep_last(history, n):
    # 切片：只拿最後 n 則，原本的 list 不會變
    return history[-n:]

history = [  # 程式自己保存的對話紀錄
    {"role": "user", "content": "我喜歡烏龍茶。"},
    {"role": "assistant", "content": "好的，記住了。"},
    {"role": "user", "content": "我剛才說喜歡什麼？"},
]
# 每一組：(保留幾則, 正確筆數, 看不看得到原話)
cases = [(3, 3, True), (2, 2, False), (1, 1, False)]

for n, want_len, want_seen in cases:
    sent = keep_last(history, n)  # 這次要送出的訊息
    # 原話「烏龍茶」還在不在送出的訊息裡
    seen = any("烏龍茶" in m["content"] for m in sent)
    ok = len(sent) == want_len and seen == want_seen
    mark = "✓" if ok else "✗"
    print(f"{mark} 留 {n} 則：送出 {len(sent)} 筆，"
          f"看得到原話 {seen}")
