"""對話記憶：只送出最後 n 則，看看原話還在不在（離線，不需要 .env）。

在 repo 根目錄執行：
    python demo/conversation-history/trim_history.py
"""

history = [  # 程式自己保存的對話紀錄，一則一個 dict
    {"role": "user", "content": "我喜歡烏龍茶。"},
    {"role": "assistant", "content": "好的，記住了。"},
    {"role": "user", "content": "我剛才說喜歡什麼？"},
]

for n in [3, 2, 1]:
    sent = history[-n:]   # 只拿最後 n 則
    print(f"送 {n} 則：")
    for m in sent:
        print("   ", m["role"], "：", m["content"])
