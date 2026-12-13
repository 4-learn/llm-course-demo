"""這具壞了：corpses/l22/kb_search.py

只壞一個地方。修好後輸出要和
demo/source-aware-search/kb_search.py 一模一樣。

原本用途：知識庫檢索，每段內容帶著文件 ID、版本、來源、擷取日期；
同一份文件有新舊版本時用最新版；查不到就說查無資料。
資料全是合成的。在 repo 根目錄執行：
    python corpses/l22/kb_search.py
"""
CHUNKS = [  # 模擬：從核准的 Notion 頁面切好的段落
    {"id": "KB-01", "ver": 1, "source": "退貨政策", "fetched": "10-01",
     "text": "商品到貨七日內可申請退貨。"},
    {"id": "KB-02", "ver": 1, "source": "配送說明", "fetched": "10-01",
     "text": "訂單成立後可至會員頁查詢配送狀態。"},
    {"id": "KB-01", "ver": 2, "source": "退貨政策", "fetched": "11-20",
     "text": "商品到貨十日內可申請退貨，需保留發票。"},
]


def search(query):
    # 關鍵字命中的段落
    hits = [c for c in CHUNKS if query in c["text"]]
    groups = {}
    for c in hits:  # 同一份文件的各版本收在一起
        groups.setdefault(c["id"], []).append(c)
    best = []
    for versions in groups.values():
        # 用最新版：拿 ver 來比
        c = min(versions, key=lambda v: v["ver"])
        # 複製這筆，多記一個欄位 old＝舊版數
        best.append(dict(c, old=len(versions) - 1))
    return best  # 查無 → 空清單


def cite(c):  # 一段內容＋可回查的來源標籤
    old = f"（另有 {c['old']} 個舊版）" if c["old"] else ""
    return (f"{c['id']} v{c['ver']}｜{c['source']}｜"
            f"擷取 {c['fetched']}｜{c['text']}{old}")


if __name__ == "__main__":
    for q in ["退貨", "配送", "保固"]:
        print(f"查「{q}」")
        best = search(q)
        if not best:
            print(f"  查無資料：不編答案")
        for c in best:
            print("  " + cite(c))
