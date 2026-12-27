# 第 22 講：Langflow 自訂元件「知識庫檢索」（關鍵字版，不用 embedding）
# 用法：New Custom Component → Code → Ctrl+A 全刪 → 貼上本檔全部內容 → Check & Save
# 這個檔案是貼進 Langflow 用的，不能直接用 python 執行

from lfx.custom.custom_component.component import Component
from lfx.io import MessageTextInput, Output
from lfx.schema.message import Message

CHUNKS = [  # 同 demo/source-aware-search/kb_search.py（合成）
    {"id": "KB-01", "ver": 1, "source": "退貨政策", "fetched": "10-01", "text": "商品到貨七日內可申請退貨。"},
    {"id": "KB-02", "ver": 1, "source": "配送說明", "fetched": "10-01", "text": "訂單成立後可至會員頁查詢配送狀態。"},
    {"id": "KB-01", "ver": 2, "source": "退貨政策", "fetched": "11-20", "text": "商品到貨十日內可申請退貨，需保留發票。"},
]
KEYWORDS = ["退貨", "配送", "保固"]


class KBSearch(Component):
    display_name = "知識庫檢索"
    description = "關鍵字檢索；同 ID 只留最新版，每段附 ID、版本、來源、日期。"
    name = "KBSearch"
    inputs = [MessageTextInput(name="question", display_name="問題")]
    outputs = [Output(display_name="段落", name="context", method="search")]

    def search(self) -> Message:
        keys = [k for k in KEYWORDS if k in self.question]
        hits = [c for c in CHUNKS if any(k in c["text"] for k in keys)]
        groups = {}
        for c in hits:
            groups.setdefault(c["id"], []).append(c)
        lines = []
        for versions in groups.values():
            c = max(versions, key=lambda v: v["ver"])          # 最新版
            old = f"（另有 {len(versions) - 1} 個舊版）" if len(versions) > 1 else ""
            lines.append(f"[{c['id']} v{c['ver']}]｜{c['source']}｜擷取 {c['fetched']}｜{c['text']}{old}")
        self.status = lines
        return Message(text="\n".join(lines) or "（沒有找到任何資料）")
