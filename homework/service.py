"""第 2 份綜合作業：客服小幫手（第 16～22 講）

一句客人的話進來，要決定「停在哪裡、回什麼」：
    清理 → 分類（找出所有類別）→ 退貨：查知識庫附來源／訂單：查訂單／其他：交給人

你要補 4 個 TODO（每個都標了是哪一講教的）。資料全是合成的，不用網路、不呼叫模型。
對答案（repo 根目錄）：
    python homework/check.py
"""
import re

# ── 合成資料（不用改）────────────────────────────
GROUPS = {  # 類別 → 關鍵字（任一個出現就算命中）
    "退貨": ["退貨", "退款", "退掉"],
    "訂單": ["訂單", "配送", "寄到"],
}
KB = [  # 退貨知識庫：同一份文件有新舊版本
    {"id": "KB-01", "ver": 1, "text": "退貨期限：商品到貨七日內可申請。"},
    {"id": "KB-01", "ver": 2, "text": "退貨期限：商品到貨十日內可申請，需保留發票。"},
    {"id": "KB-03", "ver": 1, "text": "退貨運費：由客人負擔。"},
]
ORDERS = {  # 每筆訂單記著是誰的
    "ORD-1001": {"owner": "U01", "status": "配送中"},
    "ORD-1002": {"owner": "U02", "status": "已送達"},
}
ASK_HUMAN = "這個問題請專人為您確認"


# ── 任務 1：清理＋找出所有類別（第 21、22 講）─────────
def normalize(text):
    # 已經做好：把各種空白（半形、全形、Tab）收成一個半形空格
    return " ".join(text.split())


def classify(clean):
    # TODO 任務 1：回傳「所有」命中的類別名稱清單，照 GROUPS 的順序
    #   例：「退款後訂單還會配送嗎？」→ ["退貨", "訂單"]；「你好」→ []
    #   提示：for 類別, 關鍵字們 in GROUPS.items() ＋ any(…)（第 22 講）
    return []


# ── 任務 2：查訂單契約（第 19 講）────────────────
def get_order(user, order_id):
    # TODO 任務 2：照契約回 (狀態碼, dict)
    #   格式不對（不是字串，或不符合 ORD- 加 4 位數字）→ 422, {"ok": False, "error": "invalid_order_id"}
    #   查不到，或不是這個 user 的                  → 404, {"ok": False, "error": "not_found"}
    #   都過                                        → 200, {"ok": True, "status": 訂單狀態}
    #   提示：re.fullmatch、isinstance、ORDERS.get（第 19 講 order_api.py）
    return 500, {"ok": False, "error": "TODO"}


# ── 任務 3：知識庫取最新版、附來源（第 20 講）──────────
def search_kb(clean):
    # TODO 任務 3：找出 text 裡含有問題關鍵詞的段落，同一個 id 只留 ver 最大的，回傳清單
    #   關鍵詞：TOPICS 裡有出現在 clean 的那幾個；一個都沒有 → 回傳 []
    #   例：「退貨期限是幾天？」→ [{"id": "KB-01", "ver": 2, ...}]（不是 ver 1）
    #   提示：setdefault 分組、max(…, key=…)（第 20 講 basics/b20_group_latest.py）
    return []


TOPICS = ["期限", "運費", "發票"]


def cite(chunk):
    # 已經做好：一段內容＋來源標籤
    return chunk["text"] + " [" + chunk["id"] + " v" + str(chunk["ver"]) + "]"


# ── 任務 4：整體出口（第 16、17、22 講）─────────────
def handle(text, user="U01"):
    # TODO 任務 4：一句話 → (停在哪, 回覆)。照這個順序：
    #   1. clean = normalize(text)；空的 → ("清理", "請輸入問題")
    #   2. hits = classify(clean)
    #      沒命中      → ("分類", ASK_HUMAN)
    #      兩類以上    → ("分類", "請問您是想問退貨還是訂單？")
    #   3. 只有「退貨」→ docs = search_kb(clean)
    #      查無        → ("檢索", "證據不足：知識庫查無資料")
    #      有          → ("回答", cite(docs[0]))
    #   4. 只有「訂單」→ 從 clean 找出 ORD- 開頭的編號（re.search(r"ORD-\S+", clean)）
    #      找不到編號  → ("訂單", "請提供訂單編號")
    #      找到        → code, body = get_order(user, 編號)
    #                    200 → ("訂單", "訂單狀態：" + body["status"])
    #                    其他 → ("訂單", "查無此訂單（HTTP " + str(code) + "）")
    return ("TODO", "")


if __name__ == "__main__":
    for q in ["  退貨期限是幾天？  ", "退貨運費誰付？", "我想退貨",
              "我的訂單 ORD-1001 到哪了？", "訂單 ORD-1002 呢？", "訂單 1001 配送到哪", "訂單 ORD-10011 到哪",
              "退款後訂單還會配送嗎？", "你們週末有開嗎？", "　\t"]:
        print(repr(q), "→", handle(q))
