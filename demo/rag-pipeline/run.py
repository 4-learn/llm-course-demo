"""完整 RAG：切段 → 算向量 → 存索引 → 找最像的 k 段 → 評估找得準不準 → 附來源回答。

資料：demo/rag-taiwan/taiwan_transport.jsonl（51 段，中文維基百科，CC BY-SA 4.0）
評估題：demo/rag-pipeline/questions.jsonl（12 題，每題標出答案所在的段落 gold）
需要 .env：LLM_BASE_URL、LLM_API_KEY、LLM_MODEL、EMBED_MODEL（免費線、OpenAI、Gemini 都可以）。
在 repo 根目錄依序執行：
    python demo/rag-pipeline/run.py chunk         # 不用 API：看切段結果
    python demo/rag-pipeline/run.py index         # 呼叫 embedding API，存成 .rag/index.json
    python demo/rag-pipeline/run.py search "北車是哪裡？"
    python demo/rag-pipeline/run.py eval          # 12 題：關鍵字 vs. 向量，找得到正確段落嗎
    python demo/rag-pipeline/run.py ask "普悠瑪是什麼意思？"
"""
import argparse
import json
import math
import os
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
DATA = HERE.parent / "rag-taiwan" / "taiwan_transport.jsonl"
QUESTIONS = HERE / "questions.jsonl"
INDEX = Path(".rag") / "index.json"
SIZE = 120  # 每塊最多幾個字（照抄就好）


def load_docs():
    with open(DATA, encoding="utf-8") as f:
        return [json.loads(line) for line in f if line.strip()]


def chunk(text, size=SIZE):
    """先照句號切句，再把句子湊成不超過 size 字的塊；一句本身太長就硬切。"""
    sentences = [s for s in re.split(r"(?<=[。！？])", text) if s.strip()]
    pieces, current = [], ""
    for s in sentences:
        while len(s) > size:                 # 一句就超過上限：硬切
            pieces.append(s[:size])
            s = s[size:]
        if len(current) + len(s) > size and current:
            pieces.append(current)
            current = ""
        current += s
    if current:
        pieces.append(current)
    return pieces


def make_chunks(docs):
    chunks = []
    for d in docs:
        for i, piece in enumerate(chunk(d["text"]), 1):
            chunks.append({"id": f"{d['source']}-{i}", "source": d["source"],
                           "url": d["url"], "text": piece})
    return chunks


def client():
    from dotenv import load_dotenv
    from openai import OpenAI
    load_dotenv(".env")
    return OpenAI(api_key=os.environ["LLM_API_KEY"], base_url=os.environ["LLM_BASE_URL"])


def embed(texts, kind):
    """kind：文件用 passage、問題用 query。只有 NVIDIA 要；OpenAI、Gemini 送了會回 400。"""
    c = client()
    model = os.environ["EMBED_MODEL"]
    # extra_body：OpenAI 套件沒有的欄位放這裡，會原封不動加進送出去的 JSON
    # input_type 只有 NVIDIA 要（.env 有 EMBED_INPUT_TYPE 才送）；Gemini、OpenAI 送了會 400
    extra = {"input_type": kind} if os.environ.get("EMBED_INPUT_TYPE") else {}
    vecs = []
    for start in range(0, len(texts), 32):   # 一次送 32 塊
        r = c.embeddings.create(model=model, input=texts[start:start + 32], extra_body=extra)
        vecs += [d.embedding for d in r.data]
    return vecs


def cosine(a, b):
    dot = sum(x * y for x, y in zip(a, b))
    return dot / (math.sqrt(sum(x * x for x in a)) * math.sqrt(sum(y * y for y in b)))


def load_index():
    if not INDEX.is_file():
        sys.exit("找不到 .rag/index.json，請先執行 index。")
    return json.loads(INDEX.read_text(encoding="utf-8"))


def vector_search(index, question, k=3):
    q = embed([question], "query")[0]
    scored = [(cosine(q, c["vec"]), c) for c in index["chunks"]]
    return sorted(scored, key=lambda x: x[0], reverse=True)[:k]


def keyword_search(chunks, question, k=3):
    """第 12 講的做法再放寬：數問題裡的每個二字詞在段落中出現幾次。"""
    words = {question[i:i + 2] for i in range(len(question) - 1)
             if not re.search(r"[，。？！、「」\s]", question[i:i + 2])}
    scored = [(sum(c["text"].count(w) for w in words), c) for c in chunks]
    scored = [x for x in scored if x[0] > 0]
    return sorted(scored, key=lambda x: x[0], reverse=True)[:k]


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("step", choices=["chunk", "index", "search", "eval", "ask"])
    parser.add_argument("question", nargs="?")
    parser.add_argument("-k", type=int, default=3)
    args = parser.parse_args()
    docs = load_docs()

    if args.step == "chunk":
        chunks = make_chunks(docs)
        lens = [len(c["text"]) for c in chunks]
        print(f"{len(docs)} 段 → {len(chunks)} 塊（每塊最多 {SIZE} 字，最短 {min(lens)}、最長 {max(lens)}）")
        for c in chunks[:3]:
            print(f"  [{c['id']}] {c['text']}")
        return

    if args.step == "index":
        chunks = make_chunks(docs)
        vecs = embed([c["text"] for c in chunks], "passage")
        for c, v in zip(chunks, vecs):
            c["vec"] = v
        INDEX.parent.mkdir(exist_ok=True)
        INDEX.write_text(json.dumps({"model": os.environ.get("EMBED_MODEL"), "chunks": chunks},
                                    ensure_ascii=False), encoding="utf-8")
        print(f"存好 {len(chunks)} 塊，每塊一個 {len(vecs[0])} 維向量 → {INDEX}"
              f"（{INDEX.stat().st_size / 1e6:.1f} MB）")
        return

    index = load_index()
    if args.step == "search":
        for score, c in vector_search(index, args.question, args.k):
            print(f"{score:.3f} [{c['id']}] {c['text'][:50]}……")
        return

    if args.step == "eval":
        qs = [json.loads(line) for line in QUESTIONS.read_text(encoding="utf-8").splitlines() if line.strip()]
        hit = {"關鍵字": 0, "向量": 0}
        for item in qs:
            row = []
            for name, found in (("關鍵字", keyword_search(index["chunks"], item["q"], args.k)),
                                ("向量", vector_search(index, item["q"], args.k))):
                ok = any(c["source"] == item["gold"] for _, c in found)
                hit[name] += ok
                row.append("✓" if ok else "✗")
            print(f"{row[0]} {row[1]}  {item['q']}（答案在 {item['gold']}）")
        n = len(qs)
        print(f"前 {args.k} 塊有找到正確段落：關鍵字 {hit['關鍵字']}/{n}、向量 {hit['向量']}/{n}")
        return

    # ask：找 k 塊 → 交給模型 → 程式附上真的有給它的來源
    found = vector_search(index, args.question, args.k)
    context = "\n".join(f"[{c['id']}] {c['text']}" for _, c in found)
    prompt = ("只根據下面的資料，用一句繁體中文回答問題；資料沒有答案就只回「資料不足」。\n"
              f"{context}\n問題：{args.question}")
    r = client().chat.completions.create(model=os.environ["LLM_MODEL"],
                                         messages=[{"role": "user", "content": prompt}],
                                         max_completion_tokens=4096)
    print("答：", (r.choices[0].message.content or "（空白回覆）").strip())
    for score, c in found:                  # 來源由程式附上，不靠模型自己寫
        print(f"  來源 {score:.3f} [{c['id']}] {c['url']}")


if __name__ == "__main__":
    main()
