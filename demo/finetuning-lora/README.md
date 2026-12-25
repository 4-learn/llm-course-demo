# 第 14 講：教小模型學會館內代碼——LoRA 闖關（Windows、Linux、Mac 都能跑）

只要 repo 根目錄的 `requirements.txt`（含 torch、transformers、peft、sentencepiece），不需要顯卡。
任務：圖書館櫃台的留言轉成館內代碼 `LIB-A` 借書、`LIB-B` 還書、`LIB-C` 預約（虛構規則，合成資料）。

## 指令（在 repo 根目錄依序執行）

```bash
python demo/finetuning-lora/run.py download        # 下載 Qwen2.5-0.5B-Instruct（約 988 MB）→ .lora14/model/
python demo/finetuning-lora/compare.py --exam30    # 第 1～3 關：直接問、提示詞、RAG
python demo/finetuning-lora/clean_data.py          # 第 4 關：體檢 raw.jsonl（31 行）→ 留下 24 筆＝train.jsonl
python demo/finetuning-lora/run.py check           # 檢查 train／valid／test 欄位與不重複
python demo/finetuning-lora/run.py base            # 第 5 關：先考原模型
python demo/finetuning-lora/run.py train           # 第 5 關：訓練 LoRA，預設 120 步 → .lora14/adapter/
python demo/finetuning-lora/run.py adapter --exam30   # 第 6 關：重考
python demo/finetuning-lora/run.py merge           # 第 7 關 ①：融合 → .lora14/fused/
python demo/finetuning-lora/fuse.py gguf           # 第 7 關 ②：轉 GGUF（第一次會下載 llama.cpp 轉檔程式約 5 MB）
python demo/finetuning-lora/fuse.py ollama         # 第 7 關 ③：匯入 Ollama → lib-lora、lib-base
python demo/finetuning-lora/ask_fused.py --exam30  # 第 7 關 ④：OpenAI SDK 考試（要開著 Ollama）
python demo/finetuning-lora/run.py train-full      # 隱藏關：全量微調（記憶體約 7 GB）
python demo/finetuning-lora/run.py full --exam30
python demo/finetuning-lora/compare.py --ollama qwen3:4b-instruct --exam30   # 對照：4B 模型＋提示詞
```

## 實測（2026-12-25）

| 0.5B | 不給提示 | 提示詞 | RAG | LoRA 120 步 | 融合→Ollama | 全量 120 步 |
|---|---|---|---|---|---|---|
| 原 6 題 | 0/6 | 3/6 | 2/6 | 6/6 | 6/6 | 3/6 |
| 30 題 | 0/30 | 19/30 | 4/30 | 26/30 | 26/30 | 17/30 |

- 4B（qwen3:4b-instruct，Ollama）30 題：不給提示 0、提示詞 28、RAG 24。
- LoRA 步數（4-learn，Linux 4 核 CPU）：60 步 226 秒 19/30；120 步 286 秒 26/30（seed 7：25/30）；180 步 426 秒 28/30；360 步 866 秒 28/30。記憶體約 3.2 GB，修正貼 5,879,992 bytes，可訓練 0.296%。
- 老師 Mac（M4 Pro）的 CPU：LoRA 120 步 28 秒；全量 120 步 86 秒、記憶體約 7.0 GB、存檔 1.98 GB；merge 約 3 秒；gguf 約 13 秒。
- 第 3 關 RAG 是簡化版：用「相同的字有幾個」找最像的 3 筆；第 12 講用 embedding 找會更準，原理一樣。

## 第 7 關為什麼要融合

Ollama 0.40.22 實測：`ADAPTER` 外掛修正貼 → `Error: LoRA adapters are no longer supported`。
所以要把修正貼融合進原模型（`run.py merge`），再用 llama.cpp 的 `convert_hf_to_gguf.py` 轉成 GGUF（`--outtype f16` 不壓縮），`ollama create` 匯入。
備課時另外踩過：融合後的 safetensors 直接 `FROM` → `unsupported ... architecture`；某些工具內建的 GGUF 匯出不支援 qwen2。錯誤訊息讀完，就知道是哪一步、哪個工具不支援。

## workshop

- `corpses/l14c/clean_data.py`：考題那關少了 `continue` → 25 筆、和 train.jsonl 對不上。
- `corpses/l14d/fuse.py`：lib-lora 的 Modelfile 指到原模型 → `ollama list` 兩個 ID 一樣、考 0/6。
