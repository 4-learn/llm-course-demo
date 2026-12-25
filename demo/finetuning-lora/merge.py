"""第 14 講第 7 關 ①：把修正貼「融合」進原模型，變成一個完整的新模型。

融合後就撕不掉了，但 Ollama 能跑（接著 to_gguf.py、to_ollama.py）。在 repo 根目錄執行：
    python demo/finetuning-lora/merge.py
"""
from peft import PeftModel

from _tools import load_model, save

model = load_model()                                           # 原模型
model = PeftModel.from_pretrained(model, ".lora14/adapter")    # 貼上修正貼
model = model.merge_and_unload()                               # 把修正貼印進原模型
save(model, ".lora14/fused")
