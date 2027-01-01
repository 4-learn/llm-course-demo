"""這具壞了：corpses/l12/fake_source.py

模型老實回「資料不足」，程式卻還是附上三個來源。
客人會以為「說明裡有寫」。只壞一個函式：pick_sources。

需要 .env 的 LLM_*、EMBED_MODEL，要連網。在 repo 根目錄執行：
    python corpses/l12/fake_source.py
"""
import re
import sys

sys.path.insert(0, "demo/rag-pipeline")
from rag_tools import ask, cosine, embed
from faq_data import DOCS

doc_vecs = embed([d["text"] for d in DOCS], "passage")


def search(question, k=3):                 # 和第 1 步一樣，只是整筆留下
    q_vec = embed([question], "query")[0]
    scores = [(cosine(q_vec, v), d["id"]) for v, d in zip(doc_vecs, DOCS)]
    best = [doc_id for score, doc_id in sorted(scores, reverse=True)[:k]]
    return [d for d in DOCS if d["id"] in best]


def answer(question):
    found = search(question)
    context = "\n".join(f"[{d['id']}] {d['text']}" for d in found)   # 每句前面加代號
    reply = ask(f"""只根據下面的資料，用一句繁體中文回答客人，句尾附上用到的代號，例如 [FAQ-9]。
資料沒有答案，就只回「資料不足」，不要附代號。

資料：
{context}

客人：{question}""")
    return reply, pick_sources(reply, [d["id"] for d in found])


def pick_sources(reply, given):
    """reply：模型的回答；given：這次給它看的 3 個代號。回傳要附給客人的來源。"""
    return given


# 每一題：(問題, 應該附的來源)
CASES = [
    ("杯子收到就裂了，錢拿得回來嗎？", ["FAQ-1"]),
    ("壽星有優惠嗎？", ["FAQ-5"]),
    ("你們有賣飛機票嗎？", []),
]
right = 0
for question, want in CASES:
    reply, sources = answer(question)
    ok = sources == want
    right += ok
    print("✓" if ok else "✗", question, "→", reply)
    print("   來源：", sources, "" if ok else f"（應該是 {want}）")
print(f"過關 {right}／{len(CASES)} 題")
