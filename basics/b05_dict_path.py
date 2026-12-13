"""basics/b05_dict_path.py：最小範例。

新工具：一層一層取值 d["a"][0]["b"]，和 dict 的 .get()
不用上網。在 repo 根目錄執行：
    python basics/b05_dict_path.py
"""

# 模型的回應：dict 裡有 list，list 裡又有 dict
msg = {"role": "assistant", "content": "您好！"}
resp = {"choices": [{"message": msg}],
        "usage": {"total_tokens": 724}}

# 1. 一層一層往下拿：[ ] 裡放 key 或位置
print("1.", resp["usage"]["total_tokens"])
print("2.", resp["choices"][0]["message"]["content"])

# 2. .get(key)：沒有這個 key 就回傳 None，不報錯
print("3.", msg.get("content"))
print("4.", msg.get("reasoning_content"))

# 3. 用 [ ] 拿不存在的 key：KeyError
try:                    # 試著做；出錯就跳到 except
    print(msg["reasoning_content"])
except KeyError as e:
    print("5. KeyError:", e)
