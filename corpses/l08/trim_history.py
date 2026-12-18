"""這具壞了：corpses/l08/trim_history.py

只壞一個地方。修好後，輸出要和 demo/conversation-history/trim_history.py 一樣。

在 repo 根目錄執行：
    python corpses/l08/trim_history.py
"""

history = [  # 程式自己保存的對話紀錄，一則一個 dict
    {"role": "user", "content": "我喜歡烏龍茶。"},
    {"role": "assistant", "content": "好的，記住了。"},
    {"role": "user", "content": "我剛才說喜歡什麼？"},
]

for n in [3, 2, 1]:
    sent = history[n:]    # 只拿最後 n 則
    print(f"送 {n} 則：")
    for m in sent:
        print("   ", m["role"], "：", m["content"])
