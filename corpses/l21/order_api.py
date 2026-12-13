"""這具壞了：corpses/l21/order_api.py

只壞一個地方。修好後輸出要和
demo/safe-tool/order_api.py 一模一樣。

原本用途：查訂單工具的 API 契約——先驗格式，再驗權限，最後才查資料。
規則：格式不對回 422；查不到「或不是你的訂單」都回 404，
不能讓 U01 看到 U02 的訂單。資料全是合成的。在 repo 根目錄執行：
    python corpses/l21/order_api.py
"""
import json
import re

ORDERS = {  # 合成資料：每筆訂單記著是誰的
    "ORD-1001": {"owner": "U01", "status": "配送中"},
    "ORD-1002": {"owner": "U02", "status": "已送達"},
}


def get_order(user, order_id):  # 一次呼叫＝一個請求
    if not isinstance(order_id, str) or not re.fullmatch(
            r"ORD-[0-9]{4}", order_id):
        return 422, {"ok": False, "error": "invalid_order_id"}
    order = ORDERS.get(order_id)  # 查不到回 None
    if order is None:  # 授權
        return 404, {"ok": False, "error": "not_found"}
    return 200, {"ok": True, "status": order["status"]}


TESTS = [("U01", "ORD-1001"), ("U01", "1234"), ("U01", "ORD-10011"),
         ("U01", 1001), ("U01", "ORD-9999"), ("U01", "ORD-1002")]
for user, oid in TESTS:
    code, body = get_order(user, oid)
    print(user, repr(oid).ljust(11), code,
          json.dumps(body, ensure_ascii=False))
