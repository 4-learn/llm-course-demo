"""RAG 前先分類：找出「所有」命中的類別，再決定走哪個出口。

四種出口，每一種都要能說出「停在哪個節點」：
  分類節點：沒命中 → 人工確認（未知）；命中兩類以上 → 請使用者澄清
  檢索節點：分到庫了但查無資料 → 證據不足（不是分類錯）
  都過了    → 用找到的文件回答
資料全是合成的，不呼叫模型。在 repo 根目錄執行：
    python demo/question-routing/route_fallback.py
"""

GROUPS = {  # 類別 → 同義詞（任一個出現就算命中）
    "退貨庫": ["退貨", "退款", "退掉"],
    "訂單庫": ["訂單", "配送", "寄到"],
}
DOCS = {  # 模擬兩個知識庫：每筆是一段文件
    "退貨庫": ["申請退款：到會員中心按「申請退貨」。",
             "退貨期限：收到商品 7 天內。"],
    "訂單庫": ["查詢配送：輸入訂單編號即可看到物流。"],
}


def classify(q):
    # 每一類都檢查，命中的全部收起來
    return [g for g, ws in GROUPS.items() if any(w in q for w in ws)]


TOPICS = ["申請", "期限", "配送", "運費"]  # 模擬檢索用的主題詞


def search(group, q):
    # 模擬檢索：問題裡的主題詞，有出現在文件裡才算找到
    ws = [w for w in TOPICS if w in q]
    return [d for d in DOCS[group] if any(w in d for w in ws)]


def handle(q):
    hits = classify(q)
    if not hits:
        return "分類", "人工確認：不知道是哪一類"
    if len(hits) > 1:
        return "分類", "請澄清：同時問了" + "和".join(hits)
    docs = search(hits[0], q)
    if not docs:
        return "檢索", f"證據不足：{hits[0]} 查無資料"
    return "回答", f"{hits[0]}：{docs[0]}"


for q in ["怎麼申請退款？", "訂單配送到哪了？", "你們週末有開嗎？",
          "退款後訂單還會配送嗎？", "商品不想要了", "退貨運費誰付？"]:
    node, result = handle(q)
    print(f"{q}\n  停在[{node}] {result}")
