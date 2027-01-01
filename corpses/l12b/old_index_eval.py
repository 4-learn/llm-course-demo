"""這具壞了：corpses/l12b/old_index_eval.py

同事留下一份建好的向量索引 old_index.json，你接手後直接拿來查。
程式不會報錯，但找到的段落都不對。

提示：索引檔裡記了它是用哪個 embedding 模型建的。
需要 .env 的 LLM_*、EMBED_MODEL，要連網。在 repo 根目錄執行：
    python corpses/l12b/old_index_eval.py
"""
import json
import os
import sys

sys.path.insert(0, "demo/rag-pipeline")
from rag_tools import EMBED_MODEL, cosine, embed  # 前面幾步用過的函式
from step3_chunk import make_chunks

MODEL = EMBED_MODEL                       # 你現在用的模型
OLD = "corpses/l12b/old_index.json"       # 同事留下的索引
NEW = ".rag/l12b_index.json"              # 你重建的索引會存在這裡


def load_index():
    path = NEW if os.path.exists(NEW) else OLD
    with open(path, encoding="utf-8") as f:
        return json.load(f)


def build_index():                        # 用你現在的模型重建，只要做一次
    chunks = make_chunks()
    for start in range(0, len(chunks), 32):   # 一次送 32 塊
        part = chunks[start:start + 32]
        for c, v in zip(part, embed([c["text"] for c in part], "passage")):
            c["vec"] = v
    index = {"model": MODEL, "chunks": chunks}
    os.makedirs(".rag", exist_ok=True)
    with open(NEW, "w", encoding="utf-8") as f:
        json.dump(index, f, ensure_ascii=False)
    print("索引重建好了：", MODEL)
    return index


index = load_index()

with open("demo/rag-pipeline/questions.jsonl", encoding="utf-8") as f:
    questions = [json.loads(line) for line in f if line.strip()]
q_vecs = embed([q["q"] for q in questions], "query")

right = 0
for q, q_vec in zip(questions, q_vecs):
    scores = [(cosine(q_vec, c["vec"]), c["id"], c["source"]) for c in index["chunks"]]
    top3 = sorted(scores, reverse=True)[:3]
    ok = q["gold"] in [source for _, _, source in top3]
    right += ok
    print("✓" if ok else "✗", q["q"], "→", top3[0][1], f"（{top3[0][0]:.3f}）")
print(f"前 3 塊有找到正確段落：{right}／{len(questions)} 題")
