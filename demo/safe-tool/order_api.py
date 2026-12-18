"""把查訂單工具寫成「API 契約」：先驗格式，再驗權限，最後才查資料。

模擬 FastAPI 端點的行為（狀態碼＋JSON 回應），但不啟動 Web 服務、
不需要安裝 FastAPI。訂單與使用者都是合成資料。在 repo 根目錄執行：
    python demo/safe-tool/order_api.py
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
    if order is None or order["owner"] != user:  # 授權
        return 404, {"ok": False, "error": "not_found"}
    return 200, {"ok": True, "status": order["status"]}


TESTS = [("U01", "ORD-1001"), ("U01", "1234"), ("U01", "ORD-10011"),
         ("U01", 1001), ("U01", "ORD-9999"), ("U01", "ORD-1002")]
if __name__ == "__main__":  # 被 order_service.py import 時不跑（照抄就好）
    for user, oid in TESTS:
        code, body = get_order(user, oid)
        print(user, repr(oid).ljust(11), code,
              json.dumps(body, ensure_ascii=False))
