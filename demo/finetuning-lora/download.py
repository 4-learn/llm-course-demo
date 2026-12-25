"""第 14 講準備：下載 0.5B 原模型（約 988 MB）到 .lora14/model/。

只要下載一次。在 repo 根目錄執行：
    python demo/finetuning-lora/download.py
"""
from huggingface_hub import snapshot_download

snapshot_download(
    "Qwen/Qwen2.5-0.5B-Instruct",                          # 模型名稱（第 03 講）
    revision="7ae557604adf67be50417f59c2c2f167def9a775",   # 固定版本，大家下載到的一樣
    local_dir=".lora14/model",                             # 存到哪
    allow_patterns=["*.json", "*.safetensors", "*.txt", "*.jinja"],  # 只抓需要的檔案
)
print("下載完成：.lora14/model")
