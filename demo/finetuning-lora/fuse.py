"""第 14 講第 7 關：把 LoRA 修正貼「融合」進原模型，交給 Ollama 跑。

外掛修正貼（第 6 關）要用 Python 載入；Ollama 新版已不支援外掛 LoRA。
融合後變成一個完整的新模型，轉成 GGUF 格式，Ollama 就能像一般模型一樣跑，
學生用第 05 講的 OpenAI SDK 就能呼叫（見 ask_fused.py）。

① 融合（Windows、Linux、Mac 都能跑）：
    python demo/finetuning-lora/run_cpu.py merge   # 用 run_cpu.py train 練好的修正貼
    python demo/finetuning-lora/fuse.py fuse      # 或：Mac 加速版，用 run.py train（MLX）練好的修正貼
②③ 兩步都跨平台：
    python demo/finetuning-lora/fuse.py gguf      # ② 轉 GGUF：lib-lora.gguf（另轉原模型 lib-base.gguf 對照）
    python demo/finetuning-lora/fuse.py ollama    # ③ 匯入 Ollama：lib-lora、lib-base
② 會用到 llama.cpp 的轉檔程式（只下載需要的兩個資料夾，約 5 MB，放在 .lora14/llama.cpp/）。
"""
import argparse
import subprocess
import sys
from pathlib import Path

WORK = Path(".lora14")
FUSED = WORK / "fused"                 # 融合後的完整模型（safetensors）
GGUF = WORK / "lib-lora.gguf"          # 融合後的模型，Ollama 吃的格式
BASE = WORK / "lib-base.gguf"          # 原模型（對照組）
TOOLS = WORK / "llama.cpp"             # llama.cpp 的轉檔程式
NAME = "lib-lora"                      # 匯入 Ollama 後的模型名稱


def run(cmd, **kw):
    print("$", " ".join(str(c) for c in cmd))
    subprocess.run([str(c) for c in cmd], check=True, **kw)


def fuse():
    if not (WORK / "adapter" / "adapters.safetensors").is_file():
        raise SystemExit("找不到修正貼：請先跑 python demo/finetuning-lora/run.py train")
    cli = Path(sys.executable).with_name("mlx_lm.fuse")      # 和 mlx_lm.lora 同一個套件
    run([cli, "--model", WORK / "model",                   # 原模型
         "--adapter-path", WORK / "adapter",               # 修正貼
         "--save-path", FUSED])                            # 融合結果


def gguf():
    if not (FUSED / "config.json").is_file():
        raise SystemExit("找不到融合後的模型：請先跑 fuse")
    if not (TOOLS / "convert_hf_to_gguf.py").is_file():    # 第一次才下載
        run(["git", "clone", "--depth", "1", "--filter=blob:none", "--sparse",
             "https://github.com/ggml-org/llama.cpp", TOOLS])
        run(["git", "sparse-checkout", "set", "conversion", "gguf-py"], cwd=TOOLS)
    run([sys.executable, TOOLS / "convert_hf_to_gguf.py", FUSED,
         "--outfile", GGUF, "--outtype", "f16"])           # f16：不壓縮，分數和 MLX 一樣
    run([sys.executable, TOOLS / "convert_hf_to_gguf.py", WORK / "model",
         "--outfile", BASE, "--outtype", "f16"])           # 原模型也轉一份，當對照組


def ollama():
    if not GGUF.is_file():
        raise SystemExit("找不到 GGUF：請先跑 gguf")
    for name, path in ((NAME, GGUF), ("lib-base", BASE)):  # 融合後、原模型各建一個
        modelfile = WORK / f"Modelfile.{name}"
        modelfile.write_text(f"FROM {path.resolve()}\n")   # 一行就夠：從這個檔案建模型
        run(["ollama", "create", name, "-f", modelfile])
    run(["ollama", "list"])


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("step", choices=["fuse", "gguf", "ollama"])
    {"fuse": fuse, "gguf": gguf, "ollama": ollama}[p.parse_args().step]()
