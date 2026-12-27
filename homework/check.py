"""對答案：python homework/check.py

四個任務各自檢查，各給 ✓／✗。任務 1～3 互不影響，可以一項一項做；
任務 4（整體出口）會用到 1～3，前面沒做完它也過不了。
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import service as s  # noqa: E402


def run(name, cases, hint):
    got = []
    for f, args, want in cases:
        try:
            r = f(*args)
        except Exception as e:  # 學生的程式出錯，也算這項沒過，但不中斷其他項
            r = type(e).__name__ + ": " + str(e)
        got.append(r)
        if r != want:
            print("✗", name)
            print("    輸入", args, "→ 得到", repr(r))
            print("    應該是", repr(want))
            print("    提示：", hint)
            return False
    print("✓", name)
    return True


T1 = [(s.classify, ("退款後訂單還會配送嗎？",), ["退貨", "訂單"]),
      (s.classify, ("我想退掉",), ["退貨"]),
      (s.classify, ("包裹寄到哪",), ["訂單"]),
      (s.classify, ("你好",), [])]
T2 = [(s.get_order, ("U01", "ORD-1001"), (200, {"ok": True, "status": "配送中"})),
      (s.get_order, ("U01", "1234"), (422, {"ok": False, "error": "invalid_order_id"})),
      (s.get_order, ("U01", "ORD-10011"), (422, {"ok": False, "error": "invalid_order_id"})),
      (s.get_order, ("U01", 1001), (422, {"ok": False, "error": "invalid_order_id"})),
      (s.get_order, ("U01", "ORD-9999"), (404, {"ok": False, "error": "not_found"})),
      (s.get_order, ("U01", "ORD-1002"), (404, {"ok": False, "error": "not_found"}))]
def kb_ids(q):  # 只比對 id 和版本
    return [(c["id"], c["ver"]) for c in s.search_kb(q)]


T3 = [(kb_ids, ("退貨期限是幾天？",), [("KB-01", 2)]),
      (kb_ids, ("退貨運費誰付？",), [("KB-03", 1)]),
      (kb_ids, ("我想退貨",), [])]
T4 = [(s.handle, ("  退貨期限是幾天？  ",), ("回答", "退貨期限：商品到貨十日內可申請，需保留發票。 [KB-01 v2]")),
      (s.handle, ("我想退貨",), ("檢索", "證據不足：知識庫查無資料")),
      (s.handle, ("我的訂單 ORD-1001 到哪了？",), ("訂單", "訂單狀態：配送中")),
      (s.handle, ("訂單 ORD-1002 呢？",), ("訂單", "查無此訂單（HTTP 404）")),
      (s.handle, ("訂單 ORD-10011 到哪",), ("訂單", "查無此訂單（HTTP 422）")),
      (s.handle, ("訂單 1001 配送到哪",), ("訂單", "請提供訂單編號")),
      (s.handle, ("退款後訂單還會配送嗎？",), ("分類", "請問您是想問退貨還是訂單？")),
      (s.handle, ("你們週末有開嗎？",), ("分類", s.ASK_HUMAN)),
      (s.handle, ("　\t",), ("清理", "請輸入問題"))]

ok = [run("任務 1 找出所有類別（第 22 講）", T1, "每一類都檢查，命中的全收；用 GROUPS.items() 和 any()"),
      run("任務 2 查訂單契約（第 19 講）", T2, "先檢查型別和格式（422），再查有沒有、是不是你的（404）"),
      run("任務 3 知識庫取最新版（第 20 講）", T3, "同一個 id 只留 ver 最大的；沒有關鍵詞就回 []"),
      run("任務 4 整體出口（第 16、17、22 講）", T4, "照 handle 註解的順序；分類停下的不去檢索")]
print()
print("✓ 作業完成：四項都過了" if all(ok) else "✗ 還沒完成：照上面 ✗ 那一行修（" + str(sum(ok)) + "／4）")
