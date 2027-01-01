"""第 4 步：每一塊算一個向量，存成檔案。文件沒變就只做這一次。

在 repo 根目錄執行：
    python demo/rag-pipeline/step4_index.py
"""
import json
import os

from rag_tools import EMBED_MODEL, embed
from step3_chunk import make_chunks

INDEX = ".rag/index.json"


def build_index():
    chunks = make_chunks()
    for start in range(0, len(chunks), 32):                       # ① 一次送 32 塊
        part = chunks[start:start + 32]
        vecs = embed([c["text"] for c in part], "passage")
        for c, v in zip(part, vecs):
            c["vec"] = v                                          # ② 每塊多一個欄位
        print(f"  算好 {start + len(part)}／{len(chunks)} 塊")
    index = {"model": EMBED_MODEL, "chunks": chunks}              # ③ 記下用哪個模型
    os.makedirs(".rag", exist_ok=True)
    with open(INDEX, "w", encoding="utf-8") as f:
        json.dump(index, f, ensure_ascii=False)
    return index


def load_index():
    with open(INDEX, encoding="utf-8") as f:
        return json.load(f)


if __name__ == "__main__":
    index = build_index()
    first = index["chunks"][0]
    print("第 1 塊：", first["id"], first["text"][:20], "……")
    print("  它的向量：", [round(x, 3) for x in first["vec"][:4]], f"…… 共 {len(first['vec'])} 個數字")
    print(f"存好了：{INDEX}，{os.path.getsize(INDEX) / 1e6:.1f} MB，模型 {index['model']}")
