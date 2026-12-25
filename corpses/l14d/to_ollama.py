"""第 14 講 workshop（壞掉的版本，只壞一個地方）：第 7 關 ③，把兩個 GGUF 匯入 Ollama，取名 lib-lora、lib-base。

Modelfile 只要一行：FROM 檔案路徑。要先開著 Ollama。在 repo 根目錄執行：
    python corpses/l14d/to_ollama.py
"""
import os
import subprocess

for name in ["lib-lora", "lib-base"]:
    gguf = os.path.abspath(".lora14/lib-base.gguf")       # 要匯入的檔案
    modelfile = ".lora14/Modelfile." + name
    with open(modelfile, "w", encoding="utf-8") as f:
        f.write("FROM " + gguf + "\n")                     # 一行就夠
    print("$ ollama create", name, "-f", modelfile)
    subprocess.run(["ollama", "create", name, "-f", modelfile], check=True)

subprocess.run(["ollama", "list"], check=True)             # 兩個 ID 應該不一樣
