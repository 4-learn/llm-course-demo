"""第 1 步：找到最像的 3 句，放進提示詞，讓 LLM 回答。這就是最小的 RAG。

在 repo 根目錄執行：
    python demo/rag-pipeline/step1_answer.py
"""
from rag_tools import ask, cosine, embed

FAQ = ["瑕疵品可申請全額退款。", "訂單滿一千元免運費。",
       "商品出貨後約三天送達。", "客服時間是週一到週五。",
       "會員生日當月享九折。", "可開立公司統一編號發票。",
       "付款方式有信用卡與超商付款。", "忘記密碼可用電子信箱重設。"]
question = "杯子收到就裂了，錢拿得回來嗎？"

# ① 找：問題和每一句比，留下最像的 3 句
faq_vecs = embed(FAQ, "passage")
q_vec = embed([question], "query")[0]
scores = [(cosine(q_vec, v), text) for v, text in zip(faq_vecs, FAQ)]
top3 = sorted(scores, reverse=True)[:3]

# ② 放：把 3 句接成一段，放進提示詞
context = "\n".join(text for score, text in top3)
prompt = f"""只根據下面的資料，用一句繁體中文回答客人。
資料沒有答案，就只回「資料不足」。

資料：
{context}

客人：{question}"""
print("=== 送給模型的提示詞 ===")
print(prompt)

# ③ 答：交給 LLM
print("\n=== 直接問，不給資料 ===")
print(ask("用一句繁體中文回答客人：" + question))
print("\n=== 給資料再問（RAG）===")
print(ask(prompt))
