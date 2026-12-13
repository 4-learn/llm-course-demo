"""這具壞了：corpses/l05/read_reply.py

只壞一個地方。修好後，輸出要和 demo/first-llm-api/read_reply.py 一樣。

sample_*.json 是 2026-12-13 免費線 nemotron 的真實回應（reasoning 已截短）。
不用上網、不用金鑰。在 repo 根目錄執行：
    python corpses/l05/read_reply.py
"""

import json

FILES = ["demo/first-llm-api/sample_stop.json",
         "demo/first-llm-api/sample_length.json"]

for path in FILES:
    with open(path, encoding="utf-8") as f:
        resp = json.load(f)          # JSON 檔 → dict
    choice = resp["choices"][0]      # 第一個候選回答
    msg = choice["message"]          # 模型說的那一則
    content = msg.get("reasoning_content")  # 沒有就是 None
    reason = choice["finish_reason"]  # 為什麼停下來
    used = resp["usage"]["total_tokens"]  # 總 token
    print("檔案：", path.split("/")[-1])
    if content:                      # None 和 "" 都算沒有
        print("  回答：", content)
    else:
        print("  沒有可見回答，finish_reason =", reason)
    print("  token：", used)
