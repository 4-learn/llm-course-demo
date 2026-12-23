"""選做：用真的 embedding 試加權混合，看「最像哪一句」怎麼隨權重改變。

需要 .env（EMBED_MODEL、EMBED_INPUT_TYPE；參考 .env.example），在 repo 根目錄執行：
    python demo/weighted-vector-mixing/embed_mix.py
只送合成的客服句子。向量數字每次可能有極小差異。
"""

import math
import os

from dotenv import load_dotenv
from openai import OpenAI


def embed(client, texts):
    # extra_body：OpenAI 套件沒有的欄位放這裡，會原封不動加進送出去的 JSON
    # input_type 只有 NVIDIA 要（.env 有 EMBED_INPUT_TYPE 才送）；Gemini、OpenAI 送了會 400
    t = os.environ.get("EMBED_INPUT_TYPE")
    extra = {"input_type": t} if t else {}
    r = client.embeddings.create(model=os.environ["EMBED_MODEL"],
                                 input=texts, extra_body=extra)
    return [d.embedding for d in r.data]


def cosine(u, v):
    # 餘弦相似度：方向越像，越接近 1（照抄就好）
    dot = sum(x * y for x, y in zip(u, v))
    return dot / (math.sqrt(sum(x * x for x in u)) * math.sqrt(sum(y * y for y in v)))


def mix(a, b, w_a):
    if len(a) != len(b):
        raise ValueError(f"維度不同：{len(a)} 和 {len(b)}")
    return [w_a * x + (1 - w_a) * y for x, y in zip(a, b)]


if __name__ == "__main__":
    load_dotenv()
    client = OpenAI(api_key=os.environ["LLM_API_KEY"],
                    base_url=os.environ["LLM_BASE_URL"])
    docs = ["退貨需要在收到商品七天內申請。",
            "運費由買家負擔，滿千免運。",
            "門市營業時間是早上十點到晚上九點。"]
    a, b = embed(client, ["我想退貨", "運費怎麼算"])  # 來源 A、來源 B
    doc_vecs = embed(client, docs)
    print("向量長度：", len(a))
    for w_a in [1.0, 0.7, 0.5, 0.3, 0.0]:
        v = mix(a, b, w_a)
        scores = [round(cosine(v, d), 3) for d in doc_vecs]
        best = docs[scores.index(max(scores))][:6]
        print(f"A 占 {w_a:.1f}：{scores} → 最像「{best}…」")
