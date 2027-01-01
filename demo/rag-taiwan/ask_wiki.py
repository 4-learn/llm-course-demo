"""第 12 講：把找到的維基段落交給模型回答，並檢查它引用的來源。

同一題會問兩次：
  ① 不給資料，直接問（模型憑記憶回答）
  ② 先找維基段落，再交給模型（RAG）
先跑過 demo/rag-pipeline/step4_index.py 建索引（要 .env 的 EMBED_MODEL）。
小模型常常不寫來源，所以來源由程式附上：附的是「真的有給它的那幾段」。

預設用第 03 講下載的小模型 Qwen2.5-0.5B-Instruct（在自己電腦跑）。
在 repo 根目錄執行：
    python demo/rag-taiwan/ask_wiki.py
"""
from transformers import AutoModelForCausalLM, AutoTokenizer

import sys

sys.path.insert(0, "demo/rag-pipeline")
from step4_index import load_index       # 先跑過 step4_index.py
from step5_ask import search

MODEL_ID = "Qwen/Qwen2.5-0.5B-Instruct"
tokenizer = AutoTokenizer.from_pretrained(MODEL_ID)
model = AutoModelForCausalLM.from_pretrained(MODEL_ID)


def ask(prompt):                         # 第 03 講 ask_local.py 的那幾行
    messages = [{"role": "user", "content": prompt}]
    text = tokenizer.apply_chat_template(messages, tokenize=False,
                                         add_generation_prompt=True)
    inputs = tokenizer(text, return_tensors="pt")
    output = model.generate(**inputs, max_new_tokens=80, do_sample=False)
    start = inputs["input_ids"].shape[1]
    return tokenizer.decode(output[0][start:], skip_special_tokens=True).strip()


for question in ["統聯客運是什麼？", "騰雲座艙是什麼？", "鳴日號是什麼？"]:
    print("\n問：", question)
    print("  ① 直接問：", ask(question + "請用一句話回答。").replace("\n", " "))

    hits = [c for score, c in search(load_index(), question, k=2)]
    context = "\n".join(f"[{d['source']}] {d['text']}" for d in hits)
    prompt = (f"只根據下面的資料，用一句繁體中文回答問題；資料沒有答案就只回「資料不足」。"
              f"最後寫「來源：」加上方括號裡的代號。\n{context}\n問題：{question}")
    reply = ask(prompt).replace("\n", " ")
    print("  ② RAG：", reply)
    print("     模型有寫來源嗎？", "有" if "來源" in reply else "沒有 → 由程式附上")
    for d in hits:                       # 程式附上真的有給模型的段落
        print(f"     來源：[{d['source']}] {d['url']}")
