"""檢查模型回覆的格式（離線，不需要 .env）。

在 repo 根目錄執行：
    python demo/prompt-template/check_reply.py
"""

import re


def parse_amount(reply):
    text = reply.strip()
    if text == "unknown":
        return None  # 模型說找不到：合法的回答
    if re.fullmatch(r"[0-9]+", text):
        return int(text)  # 純數字：接受
    raise ValueError(f"格式不符：{reply!r}")  # 其他：程式拒絕


# 模擬幾種模型可能的回覆
for reply in ["120", "unknown", "120 元", "總金額是 120", "１２０"]:
    try:
        print(f"{reply!r} → {parse_amount(reply)}")
    except ValueError as error:
        print(f"{reply!r} → 拒絕：{error}")
