"""第 03 講：from … import … 是什麼？transformers 的兩個工具各做什麼？

在 repo 根目錄執行（先跑過 demo/hf-local/ask_local.py，模型已下載）：
    python basics/b03b_from_import.py
"""

import math                     # 整個工具箱拿來（第 01 講）
print("1.", math.sqrt(16))      # 用時寫「工具箱.工具」

from math import sqrt           # 只拿 sqrt 一個
print("2.", sqrt(16))           # 直接用，不用寫 math.

# 一次拿兩個，逗號隔開
from transformers import AutoModelForCausalLM, AutoTokenizer

MODEL_ID = "Qwen/Qwen2.5-0.5B-Instruct"
tokenizer = AutoTokenizer.from_pretrained(MODEL_ID)
print("3.", type(tokenizer).__name__)     # Auto 挑的版本

ids = tokenizer.encode("我喜歡彈鋼琴")       # 文字 → 編號
print("4.", ids)
print("5.", [tokenizer.decode([i]) for i in ids])
print("6.", tokenizer.decode(ids))        # 編號 → 文字

model = AutoModelForCausalLM.from_pretrained(MODEL_ID)
print("7.", type(model).__name__)         # Auto 挑的模型
