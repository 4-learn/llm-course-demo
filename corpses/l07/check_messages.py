"""這具壞了：corpses/l07/check_messages.py

離線檢查：送給模型之前，先看 messages 組得對不對（不需要 .env）。
只壞一個地方。修好後，每一行都要是 ✓。
在 repo 根目錄執行：
    python corpses/l07/check_messages.py
"""

SYSTEM = "你從收據文字找出總金額。只回一個阿拉伯數字；找不到只回 unknown。"

# 模板：{receipt} 是空格，等一下填入收據
USER_TEMPLATE = "<receipt>\nreceipt\n</receipt>"


def build_messages(receipt):
    return [
        {"role": "system", "content": SYSTEM},
        {"role": "user", "content": USER_TEMPLATE.format(receipt=receipt)},
    ]


receipts = ["合計 NT$120", "付款完成", "小計 80，運費 40，合計 120"]
for receipt in receipts:
    messages = build_messages(receipt)
    roles = [m["role"] for m in messages]
    ok = roles == ["system", "user"] and receipt in messages[1]["content"]
    mark = "✓" if ok else "✗"
    print(f"{mark} {receipt}：roles={roles}，user 裡有這張收據：{receipt in messages[1]['content']}")
