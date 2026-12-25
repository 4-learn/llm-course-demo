"""第 14 講第 1～3 關：同一個 0.5B 小模型、同一份考卷，換三種「問法」。

① 不給提示：什麼都不加（第 1 關）
② 提示詞：把館內代碼表直接寫進提示詞（第 2 關）
③ RAG：用第 12 講的 embedding，從 24 筆練習題找最像的 3 筆當範例，再問（第 3 關）
第 1～2 關所有電腦都能跑；第 3 關要 .env 的 embedding 設定（EMBED_MODEL，第 12 講）。
先跑過 download.py。在 repo 根目錄執行（30 題每種做法約 1.5 分鐘）：
    python demo/finetuning-lora/compare.py
"""
import math
import os

from dotenv import load_dotenv
from openai import OpenAI

from _tools import answer, load_model, load_rows

# ---------- 設定 ----------
EXAM30 = False     # False：原 6 題；True：30 題
OLLAMA = ""        # 對照組：填 "qwen3:4b-instruct" 改問第 13 講 Ollama 上的大模型（要開著 Ollama）
# --------------------------

RULES = "館內代碼表：要借書、借出 → LIB-A；要還書、歸還 → LIB-B；書被借走、要預約或排隊等書 → LIB-C。"


def message_of(question):
    """題目只取「留言：」後面那段（前面的指示每題都一樣，比了沒意義）。"""
    return question.split("留言：")[-1]


def embed(texts):
    """第 12 講的寫法：一串文字 → 一串向量。"""
    t = os.environ.get("EMBED_INPUT_TYPE")
    extra = {"input_type": t} if t else {}            # 只有 NVIDIA 要 input_type
    r = embedder.embeddings.create(model=os.environ["EMBED_MODEL"], input=texts, extra_body=extra)
    vectors = []
    for d in r.data:
        vectors.append(d.embedding)
    return vectors


def cosine(u, v):
    """餘弦相似度：方向越像，越接近 1（照抄就好）。"""
    dot = sum(x * y for x, y in zip(u, v))
    return dot / (math.sqrt(sum(x * x for x in u)) * math.sqrt(sum(y * y for y in v)))


def find3(question_vector):
    """第 3 關 RAG ①②③：和 24 筆練習題比，找最像的 3 筆。"""
    scored = []
    for (q, a), v in zip(train, train_vectors):         # ① 找：每筆都比一次
        scored.append((cosine(question_vector, v), q, a))
    scored.sort(reverse=True)                           # ② 排：最像的排前面
    return scored[:3]                                   # ③ 取：前 3 筆


def build(method, question, near):
    if method == "不給提示":           # 第 1 關：直接問
        return question
    if method == "提示詞":             # 第 2 關：規則寫進提示詞
        return RULES + "\n" + question
    shots = ""                         # 第 3 關 ④：3 筆當參考資料，再接上題目
    for score, q, a in near:
        shots += "留言：" + message_of(q) + "\n代碼：" + a + "\n"
    return "參考下面幾筆已分類的留言，只回代碼。\n" + shots + question


load_dotenv()
train = load_rows("train")
if EXAM30:
    test = load_rows("exam30")
else:
    test = load_rows("test")

methods = ["不給提示", "提示詞", "RAG"]
try:                                                    # 第 3 關要 embedding：先把題目都變成向量
    embedder = OpenAI(api_key=os.environ["LLM_API_KEY"], base_url=os.environ["LLM_BASE_URL"])
    train_vectors = embed([message_of(q) for q, a in train])
    test_vectors = embed([message_of(q) for q, a in test])
except Exception as e:
    print("第 3 關跳過：embedding 叫不動（", type(e).__name__, "）。請照第 12 講設定 .env 的 EMBED_MODEL")
    methods = ["不給提示", "提示詞"]

if OLLAMA:                                             # 對照組：第 05 講的 OpenAI SDK
    client = OpenAI(base_url="http://127.0.0.1:11434/v1", api_key="ollama", max_retries=0)
else:
    model = load_model()                               # 0.5B 小模型

who = OLLAMA if OLLAMA else "0.5B"
for method in methods:
    ok = 0
    found = 0
    for i in range(len(test)):
        question, expected = test[i]
        near = []
        if method == "RAG":
            near = find3(test_vectors[i])
            codes = [a for score, q, a in near]
            if codes.count(expected) >= 2:             # 3 筆裡多數是對的代碼：資料找對了
                found += 1
        prompt = build(method, question, near)
        if OLLAMA:
            reply = client.chat.completions.create(
                model=OLLAMA, temperature=0,
                messages=[{"role": "user", "content": prompt}])
            got = reply.choices[0].message.content.strip()
        else:
            got = answer(model, prompt)
        if got == expected:
            ok += 1
    if method == "RAG":
        print(f"{who}｜RAG 找資料｜{found}/{len(test)} 題找對（3 筆裡多數是正確代碼）")
    print(f"{who}｜{method}｜{ok}/{len(test)}")
