"""basics/b11_json_dispatch.py：最小範例。

新工具：json.loads、用 dict 當白名單、** 把 dict 拆成參數
在 repo 根目錄執行：
    python basics/b11_json_dispatch.py
"""
import json

# 1. 模型傳回來的參數是「一串文字」，不是 dict
raw = '{"text": "banana", "letter": "a"}'
print("1.", type(raw).__name__, raw)

# 2. json.loads：把文字轉成 dict，才能用 ["letter"] 取值
args = json.loads(raw)
print("2.", type(args).__name__, args["letter"])


def count_letter(text, letter):
    return text.count(letter)


# 3. dict 當白名單：名字 → 函式；用 in 查有沒有登記
allowed = {"count_letter": count_letter}
print("3.", "count_letter" in allowed, "delete_file" in allowed)

# 4. ** 把 dict 拆成 text=..., letter=...（照抄就好）
print("4.", allowed["count_letter"](**args))
