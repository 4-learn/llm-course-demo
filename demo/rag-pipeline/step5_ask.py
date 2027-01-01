"""第 5 步：拿真的資料問答。第 1 步的「找、放、答」＋第 4 步的索引。

先跑過 step4_index.py，再在 repo 根目錄執行：
    python demo/rag-pipeline/step5_ask.py "普悠瑪是什麼意思？"
"""
import sys

from rag_tools import ask, cosine, embed
from step4_index import load_index


def search(index, question, k=3):
    q_vec = embed([question], "query")[0]                 # ① 只算問題這一個向量
    scores = []
    for i, c in enumerate(index["chunks"]):
        scores.append((cosine(q_vec, c["vec"]), i))       # ② 和索引裡每一塊比
    top = sorted(scores, reverse=True)[:k]
    return [(score, index["chunks"][i]) for score, i in top]


def answer(found, question):
    context = "\n".join(f"[{c['id']}] {c['text']}" for score, c in found)
    return ask(f"""只根據下面的資料，用一句繁體中文回答問題。
資料沒有答案，就只回「資料不足」。

資料：
{context}

問題：{question}""")


if __name__ == "__main__":
    question = sys.argv[1] if len(sys.argv) > 1 else "普悠瑪是什麼意思？"
    found = search(load_index(), question)
    reply = answer(found, question)
    print("問：", question)
    print("答：", reply)
    print("給模型看的 3 塊：" if "資料不足" in reply else "來源：")
    for score, c in found:                                # ③ 來源由程式附上
        print(f"  {score:.3f} [{c['id']}] {c['url']}")
