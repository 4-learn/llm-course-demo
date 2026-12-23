"""字面比對 vs. 向量相似度：同一個問題，兩種找法各找到什麼。

需要 .env 的 LLM_*、EMBED_MODEL（免費線、OpenAI、Gemini 都可以；參考 .env.example）。
只送合成文字。在 repo 根目錄執行：
    python demo/rag-retrieval/compare_retrieval.py
"""
import math
import os

from dotenv import load_dotenv
from openai import OpenAI

load_dotenv()
client = OpenAI(
    api_key=os.environ["LLM_API_KEY"],
    base_url=os.environ["LLM_BASE_URL"],
)
MODEL = os.environ["EMBED_MODEL"]

docs = ["蘋果是水果。", "茶可以熱飲或冷飲。",
        "香蕉通常是黃色。", "蘋果是一種蔬菜。"]  # 最後一句是錯的


def embed(texts, kind):
    # kind：文件用 passage、問題用 query
    # extra_body：OpenAI 套件沒有的欄位放這裡，會原封不動加進送出去的 JSON
    # input_type 只有 NVIDIA 要（.env 有 EMBED_INPUT_TYPE 才送）；Gemini、OpenAI 送了會 400
    extra = {"input_type": kind} if os.environ.get("EMBED_INPUT_TYPE") else {}
    r = client.embeddings.create(model=MODEL, input=texts, extra_body=extra)
    return [d.embedding for d in r.data]


def cosine(a, b):
    # 方向像不像：1 最像，0 無關（照抄就好）
    dot = sum(x * y for x, y in zip(a, b))
    return dot / (math.sqrt(sum(x * x for x in a)) * math.sqrt(sum(y * y for y in b)))


doc_vecs = embed(docs, "passage")
print("向量長度：", len(doc_vecs[0]))
for query in ["蘋果", "冷泡", "黃色的水果"]:
    print("問：", query)
    print("  字面比對：", [d for d in docs if query in d])
    q_vec = embed([query], "query")[0]
    scores = [(round(cosine(q_vec, v), 3), d) for v, d in zip(doc_vecs, docs)]
    for score, d in sorted(scores, reverse=True):
        print("   ", score, d)
