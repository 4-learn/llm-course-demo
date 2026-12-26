# 第 20 講：Langflow 自訂元件「知識庫檢索（向量）」
# 用法：New Custom Component → Code → Ctrl+A 全刪 → 貼上本檔全部內容 → Check & Save
# 這個檔案是貼進 Langflow 用的，不能直接用 python 執行

from lfx.custom.custom_component.component import Component
from lfx.io import HandleInput, MessageTextInput, Output
from lfx.schema.message import Message

CHUNKS = [  # 同 demo/source-aware-search/kb_search.py（合成）
    {"id": "KB-01", "ver": 1, "source": "退貨政策", "fetched": "10-01", "text": "商品到貨七日內可申請退貨。"},
    {"id": "KB-02", "ver": 1, "source": "配送說明", "fetched": "10-01", "text": "訂單成立後可至會員頁查詢配送狀態。"},
    {"id": "KB-01", "ver": 2, "source": "退貨政策", "fetched": "11-20", "text": "商品到貨十日內可申請退貨，需保留發票。"},
]


def cosine(a, b):
    dot = sum(x * y for x, y in zip(a, b))
    na = sum(x * x for x in a) ** 0.5
    nb = sum(y * y for y in b) ** 0.5
    return dot / (na * nb)


class KBVectorSearch(Component):
    display_name = "知識庫檢索（向量）"
    description = "用向量找最像的文件；同 ID 只留最新版，每段附 ID、版本、來源、日期。"
    name = "KBVectorSearch"
    inputs = [
        MessageTextInput(name="question", display_name="問題"),
        HandleInput(name="embedding", display_name="Embedding", input_types=["Embeddings"]),
    ]
    outputs = [Output(display_name="段落", name="context", method="search")]

    def search(self) -> Message:
        vecs = self.embedding.embed_documents([c["text"] for c in CHUNKS])   # 文件 → 向量
        q = self.embedding.embed_query(self.question)                       # 問題 → 向量
        best_score = {}  # 每份文件取它最像那一段的分數
        for c, v in zip(CHUNKS, vecs):
            s = cosine(q, v)
            best_score[c["id"]] = max(s, best_score.get(c["id"], -1))
        doc_id = max(best_score, key=best_score.get)  # 第 1 名（永遠有，不代表有答案）
        versions = [c for c in CHUNKS if c["id"] == doc_id]
        c = max(versions, key=lambda v: v["ver"])     # 用最新版
        old = f"（另有 {len(versions) - 1} 個舊版）" if len(versions) > 1 else ""
        line = f"[{c['id']} v{c['ver']}]｜{c['source']}｜擷取 {c['fetched']}｜{c['text']}{old}"
        self.status = line
        return Message(text=line)
