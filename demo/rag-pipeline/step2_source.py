"""第 2 步：回答要附來源；程式檢查它引用的是不是真的給過。

在 repo 根目錄執行：
    python demo/rag-pipeline/step2_source.py
"""
import re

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
    context = "\n".join(f"[{d['id']}] {d['text']}" for d in found)   # ① 每句前面加代號
    reply = ask(f"""只根據下面的資料，用一句繁體中文回答客人，句尾附上用到的代號，例如 [FAQ-9]。
資料沒有答案，就只回「資料不足」，不要附代號。

資料：
{context}

客人：{question}""")
    given = [d["id"] for d in found]
    cited = re.findall(r"FAQ-\d+", reply)                            # ② 抓出它寫的代號
    if "資料不足" in reply:
        return reply, [], "✓ 沒有答案，不附來源"
    if cited and all(c in given for c in cited):                     # ③ 每個都給過才算數
        return reply, cited, "✓ 來源有給過"
    return reply, [], "✗ 沒寫來源，或寫了沒給過的"


if __name__ == "__main__":
    for question in ["杯子收到就裂了，錢拿得回來嗎？", "壽星有優惠嗎？", "你們有賣飛機票嗎？"]:
        reply, sources, check = answer(question)
        print("問：", question)
        print("  答：", reply)
        print("  檢查：", check)
