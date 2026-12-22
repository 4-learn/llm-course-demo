"""第 03 講：把 Hugging Face 上的小模型下載到自己電腦，用 CPU 跑一次推論。

模型：Qwen/Qwen2.5-0.5B-Instruct（約 5 億參數、apache-2.0、不用登入就能下載）。
第一次執行會自動下載約 1 GB 到 ~/.cache/huggingface，之後就不用再下載。
不需要顯卡、不需要 API key、資料不會送出這台電腦。
換成 Llama、Gemma 這類要先同意條款的模型時，.env 要有 HF_TOKEN（見 .env.example）。

先安裝（只要一次，在 repo 根目錄）：
    pip install -r requirements.txt
在 repo 根目錄執行：
    python demo/hf-local/ask_local.py
    python demo/hf-local/ask_local.py "用一句話介紹鋼琴"
"""

import sys
import time

from dotenv import load_dotenv
from transformers import AutoModelForCausalLM, AutoTokenizer

load_dotenv(".env")   # 有寫 HF_TOKEN 就會自動用上；沒寫也能下載 Qwen

MODEL_ID = "Qwen/Qwen2.5-0.5B-Instruct"          # 「發布者／模型名」，第 03 講讀過它的規格
question = sys.argv[1] if len(sys.argv) > 1 else "鋼琴有幾個琴鍵？請用一句話回答。"

t0 = time.perf_counter()
tokenizer = AutoTokenizer.from_pretrained(MODEL_ID)        # 切 token 的工具
model = AutoModelForCausalLM.from_pretrained(MODEL_ID)     # 模型本體（權重）
print(f"載入模型：{time.perf_counter() - t0:.1f} 秒")

# Instruct 模型要用「對話格式」問：照抄就好
messages = [{"role": "user", "content": question}]
text = tokenizer.apply_chat_template(
    messages,
    tokenize=False,              # 先回傳文字（False）；下一行才轉成 token 編號
    add_generation_prompt=True,  # 最後加上「輪到 assistant 說話」，模型才會開始回答
)
inputs = tokenizer(text, return_tensors="pt")  # 文字 → token 編號；"pt"＝給 PyTorch 用的格式（照抄）

t0 = time.perf_counter()
output = model.generate(
    **inputs,            # 把上一步的 token 編號整包交給模型（** 照抄）
    max_new_tokens=60,   # 最多再猜 60 個 token，到了就停
    do_sample=False,     # 每次都挑機率最高的 → 每次結果一樣
)
# generate 回傳的是「問題＋回答」整串（例：43＋60＝103 個），要把問題切掉
# input_ids 是 1 列 × 43 欄的表（只問一題，所以只有 1 列）
start = inputs["input_ids"].shape[1]      # shape 是 (1, 43)，[1] 取欄數 → 問題有 43 個 token
new_tokens = output[0][start:]            # [0] 取唯一那一列；[start:] 從第 43 個切到最後 → 只剩回答
answer = tokenizer.decode(new_tokens, skip_special_tokens=True)  # 編號 → 文字；去掉 <|im_end|> 這類記號
sec = time.perf_counter() - t0

print("問題：", question)
print("回答：", answer.strip())
print(f"推論：{sec:.1f} 秒｜生出 {len(new_tokens)} 個 token")
