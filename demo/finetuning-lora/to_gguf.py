"""第 14 講第 7 關 ②：融合後的模型轉成 GGUF（Ollama 吃的格式）。

第一次會用 git 下載 llama.cpp 的轉檔程式（只拿需要的兩個資料夾，約 5 MB）。
原模型也轉一份，當對照組。在 repo 根目錄執行（約 15 秒）：
    python demo/finetuning-lora/to_gguf.py
"""
import os
import subprocess
import sys

TOOLS = ".lora14/llama.cpp"                    # 轉檔程式放這裡
CONVERT = TOOLS + "/convert_hf_to_gguf.py"

if not os.path.isfile(".lora14/fused/config.json"):
    print("找不到融合後的模型，請先執行 python demo/finetuning-lora/merge.py")
    raise SystemExit(1)

if not os.path.isfile(CONVERT):                # 第一次才下載（照抄就好）
    subprocess.run(["git", "clone", "--depth", "1", "--filter=blob:none", "--sparse",
                    "https://github.com/ggml-org/llama.cpp", TOOLS], check=True)
    subprocess.run(["git", "sparse-checkout", "set", "conversion", "gguf-py"],
                   cwd=TOOLS, check=True)

# 融合後的模型 → lib-lora.gguf；原模型 → lib-base.gguf
# --outtype f16：不壓縮，分數和第 6 關一樣
subprocess.run([sys.executable, CONVERT, ".lora14/fused",
                "--outfile", ".lora14/lib-lora.gguf", "--outtype", "f16"], check=True)
subprocess.run([sys.executable, CONVERT, ".lora14/model",
                "--outfile", ".lora14/lib-base.gguf", "--outtype", "f16"], check=True)
print("轉好了：.lora14/lib-lora.gguf、.lora14/lib-base.gguf")
