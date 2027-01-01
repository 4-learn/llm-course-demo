"""這具壞了：corpses/l11/find_faq.py

客人換句話說，客服小幫手要用 embedding 找出最相關的那句說明。
程式不會報錯，但每一題都找錯。只壞一個地方。

需要 .env 的 LLM_*、EMBED_MODEL，要連網。在 repo 根目錄執行：
    python corpses/l11/find_faq.py
"""
import math
import os

from dotenv import load_dotenv
from openai import OpenAI

load_dotenv()
client = OpenAI(api_key=os.environ["LLM_API_KEY"],
                base_url=os.environ["LLM_BASE_URL"])

FAQ = ["瑕疵品可申請全額退款。", "訂單滿一千元免運費。",
       "商品出貨後約三天送達。", "客服時間是週一到週五。",
       "會員生日當月享九折。", "可開立公司統一編號發票。",
       "付款方式有信用卡與超商付款。", "忘記密碼可用電子信箱重設。"]
CASES = [  # (客人說的, 應該找到第幾句，從 0 算)
    ("東西壞掉可以退錢嗎？", 0),
    ("買多少才不用付寄送的錢？", 1),
    ("我的包裹什麼時候會到？", 2),
    ("假日有人接電話嗎？", 3),
    ("我登不進去帳號了", 7),
]
NOT_IN_FAQ = "你們有賣飛機票嗎？"   # 說明裡沒有，過關後再看這題
THRESHOLD = 0.0                    # 分數低於它，就回「資料裡沒有」


def embed(texts, kind):  # 照抄就好：文字 → 向量，一次送一批
    extra = {"input_type": kind} if os.environ.get("EMBED_INPUT_TYPE") else {}
    r = client.embeddings.create(model=os.environ["EMBED_MODEL"],
                                 input=texts, extra_body=extra)
    return [d.embedding for d in r.data]


def cosine(a, b):        # 照抄就好：越大越像
    dot = sum(x * y for x, y in zip(a, b))
    return dot / (math.sqrt(sum(x * x for x in a)) * math.sqrt(sum(y * y for y in b)))


def search(q_vec):
    scores = [(cosine(q_vec, v), text) for v, text in zip(faq_vecs, FAQ)]
    ranked = sorted(scores)        # 排名
    return ranked[0]               # 拿最像的那一句


faq_vecs = embed(FAQ, "passage")
questions = [q for q, _ in CASES] + [NOT_IN_FAQ]
q_vecs = embed(questions, "query")

right = 0
for (question, want), vec in zip(CASES, q_vecs):
    score, text = search(vec)
    ok = text == FAQ[want]
    right += ok
    print("✓" if ok else "✗", question, "→", text, f"（{score:.3f}）")
print(f"找對 {right}／{len(CASES)} 題")

score, text = search(q_vecs[-1])
answer = text if score >= THRESHOLD else "資料裡沒有"
print("說明裡沒有的：", NOT_IN_FAQ, "→", answer, f"（{score:.3f}）")
