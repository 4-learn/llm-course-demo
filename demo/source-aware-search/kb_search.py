"""知識庫檢索（向量版）：先用向量找「最像的文件」，再拿那份文件的最新版，附來源標籤。

每段內容都帶著文件 ID、版本、來源、擷取日期。
同一份文件有新舊版本時用最新版，並標出「另有舊版」。
向量的做法同第 12 講（demo/rag-pipeline）：文件用 passage、問題用 query。
相似度只用來排名，不拿來判斷「有沒有答案」；查無要交給模型（ask_model.py）說。
需要 .env 的 LLM_*、EMBED_MODEL。資料全是合成的。在 repo 根目錄執行：
    python demo/source-aware-search/kb_search.py
"""
import math
import os

CHUNKS = [  # 模擬：從核准的 Notion 頁面切好的段落
    {"id": "KB-01", "ver": 1, "source": "退貨政策", "fetched": "10-01",
     "text": "商品到貨七日內可申請退貨。"},
    {"id": "KB-02", "ver": 1, "source": "配送說明", "fetched": "10-01",
     "text": "訂單成立後可至會員頁查詢配送狀態。"},
    {"id": "KB-01", "ver": 2, "source": "退貨政策", "fetched": "11-20",
     "text": "商品到貨十日內可申請退貨，需保留發票。"},
]


def embed(texts, kind):
    """文字 → 向量。kind：文件用 passage、問題用 query（同第 12 講）。"""
    from dotenv import load_dotenv
    from openai import OpenAI
    load_dotenv(".env")
    client = OpenAI(api_key=os.environ["LLM_API_KEY"], base_url=os.environ["LLM_BASE_URL"])
    # extra_body：OpenAI 套件沒有的欄位放這裡，會原封不動加進送出去的 JSON
    # input_type 只有 NVIDIA 要（.env 有 EMBED_INPUT_TYPE 才送）；Gemini、OpenAI 送了會 400
    extra = {"input_type": kind} if os.environ.get("EMBED_INPUT_TYPE") else {}
    r = client.embeddings.create(model=os.environ["EMBED_MODEL"], input=texts, extra_body=extra)
    return [d.embedding for d in r.data]


def cosine(a, b):
    dot = sum(x * y for x, y in zip(a, b))
    return dot / (math.sqrt(sum(x * x for x in a)) * math.sqrt(sum(y * y for y in b)))


_VECS = None


def search(question, k=1):
    """回傳最像的 k 份文件；每份都換成最新版，並記下另有幾個舊版。"""
    global _VECS
    if _VECS is None:  # 文件向量只算一次
        _VECS = embed([c["text"] for c in CHUNKS], "passage")
    q = embed([question], "query")[0]
    best_score = {}  # 每份文件取它最像的那一段分數
    for c, v in zip(CHUNKS, _VECS):
        s = cosine(q, v)
        best_score[c["id"]] = max(s, best_score.get(c["id"], -1))
    top = sorted(best_score, key=best_score.get, reverse=True)[:k]

    groups = {}
    for c in CHUNKS:  # 同一份文件的各版本收在一起（basics/b19_group_latest.py）
        groups.setdefault(c["id"], []).append(c)
    result = []
    for doc_id in top:
        versions = groups[doc_id]
        c = max(versions, key=lambda v: v["ver"])  # 用最新版
        result.append(dict(c, old=len(versions) - 1, score=round(best_score[doc_id], 3)))
    return result


def cite(c):  # 一段內容＋可回查的來源標籤
    old = f"（另有 {c['old']} 個舊版）" if c["old"] else ""
    return (f"{c['id']} v{c['ver']}｜{c['source']}｜"
            f"擷取 {c['fetched']}｜{c['text']}{old}")


if __name__ == "__main__":
    for q in ["退貨期限是幾天？", "東西不想要了可以退嗎？", "包裹什麼時候會到？", "保固多久？"]:
        keyword = [c["id"] for c in CHUNKS if q[:2] in c["text"]]  # 第 11 講的關鍵字比對（取前兩字）
        print(f"問「{q}」　關鍵字命中：{sorted(set(keyword)) or '無'}")
        for c in search(q):
            print(f"  向量第 1 名：{cite(c)}")
