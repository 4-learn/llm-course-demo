"""basics/b18_fullmatch_contract.py：最小範例。

新工具：re.fullmatch（整串都要符合格式）、回傳固定形狀的 dict（契約）
在 repo 根目錄執行：
    python basics/b18_fullmatch_contract.py
"""
import re  # 標準函式庫，不用安裝

PATTERN = r"ORD-[0-9]{4}"  # 格式：ORD- 後面剛好 4 位數字

# 1. fullmatch：整串都符合才算；不符合回 None
# 三個例子：對、多一位、小寫
for text in ["ORD-1001", "ORD-10011", "ord-1001"]:
    # 有符合 → 物件；不符合 → None
    ok = re.fullmatch(PATTERN, text) is not None
    print("1.", text, ok)


# 2. 契約：不管成功失敗，回傳的 dict 形狀都講好
def check(order_id):
    if re.fullmatch(PATTERN, order_id):  # 格式對
        return {"ok": True, "order_id": order_id}
    # 格式不對
    return {"ok": False, "error": "invalid_order_id"}


print("2.", check("ORD-1001"))
print("3.", check("1234"))
