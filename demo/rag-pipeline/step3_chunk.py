"""第 3 步：真的文件一段好幾百字，先切成小塊。不用連網。

在 repo 根目錄執行：
    python demo/rag-pipeline/step3_chunk.py
"""
import json

DATA = "demo/rag-taiwan/taiwan_transport.jsonl"   # 51 段中文維基
SIZE = 120                                         # 一塊大約幾個字；單句就超過的，整句留著


def load_docs():
    with open(DATA, encoding="utf-8") as f:
        return [json.loads(line) for line in f if line.strip()]


def chunk(text):
    sentences = text.replace("。", "。\n").split("\n")     # ① 照句號切成一句一句
    pieces = []
    current = ""
    for s in sentences:
        if current and len(current) + len(s) > SIZE:      # ② 再放就超過：先收起來
            pieces.append(current)
            current = ""
        current += s                                      # ③ 還放得下：接在後面
    if current:
        pieces.append(current)                            # ④ 最後一塊別忘了收
    return pieces


def make_chunks():
    chunks = []
    for d in load_docs():
        for i, piece in enumerate(chunk(d["text"]), start=1):
            chunks.append({"id": f"{d['source']}-{i}", "source": d["source"],
                           "url": d["url"], "text": piece})
    return chunks


if __name__ == "__main__":
    doc = [d for d in load_docs() if d["source"] == "台灣高鐵#1"][0]
    print(f"原本一整段，{len(doc['text'])} 字：")
    print(doc["text"])
    print("\n切完：")
    for piece in chunk(doc["text"]):
        print(f"（{len(piece)} 字）{piece}")
    chunks = make_chunks()
    print(f"\n全部：{len(load_docs())} 段 → {len(chunks)} 塊，最長 {max(len(c['text']) for c in chunks)} 字")
