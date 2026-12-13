"""basics/b08_list_slice.py：最小範例。

新工具：list 的 .append()（加到最後）和切片 [-n:]（只拿最後 n 筆）
在 repo 根目錄執行：
    python basics/b08_list_slice.py
"""

messages = []  # 空的 list：對話紀錄從零開始

# 1. append：一則訊息（dict）加到最後面
messages.append({"role": "user", "content": "我喜歡茶。"})
messages.append({"role": "assistant",
                 "content": "你喜歡茶。"})
messages.append({"role": "user",
                 "content": "我剛才說喜歡什麼？"})
print("1.", len(messages), "筆")

# 2. [-1]：最後一筆
print("2.", messages[-1]["content"])

# 3. [-2:]：最後兩筆（新的 list）
print("3.", [m["content"] for m in messages[-2:]])

# 4. 切片不會改到原本的 list
last_one = messages[-1:]
print("4.", len(last_one), "筆；原本還是", len(messages), "筆")
