# 第 14 講：教小模型學會館內代碼——LoRA 闖關（Windows、Linux、Mac 都能跑）

只要 repo 根目錄的 `requirements.txt`，不需要顯卡。一關一支程式；要調的設定都寫在檔案最上面，直接改數字就好。
任務：圖書館櫃台的留言轉成館內代碼 `LIB-A` 借書、`LIB-B` 還書、`LIB-C` 預約（虛構規則，合成資料）。

## 依序執行（在 repo 根目錄）

| 關卡 | 指令 | 檔頭可以改的設定 |
|---|---|---|
| 準備 | `python demo/finetuning-lora/download.py` | — |
| 第 1～3 關 | `python demo/finetuning-lora/compare.py`（第 3 關要 .env 的 EMBED_MODEL，第 12 講） | `EXAM30`、`OLLAMA` |
| 第 4 關 | `python demo/finetuning-lora/clean_data.py` | — |
| 第 1 關基線 | `python demo/finetuning-lora/exam.py` | `WHAT = "base"`、`EXAM30` |
| 第 5 關 | `python demo/finetuning-lora/train_lora.py` | `STEPS`、`LEARNING_RATE`、`SEED`、`LoraConfig` 的 `r`、`target_modules`、`layers_to_transform` |
| 第 6 關 | `python demo/finetuning-lora/exam.py` | `WHAT = "lora"` |
| 第 7 關 ① | `python demo/finetuning-lora/merge.py` | — |
| 第 7 關 ② | `python demo/finetuning-lora/to_gguf.py` | — |
| 第 7 關 ③ | `python demo/finetuning-lora/to_ollama.py` | —（要開著 Ollama） |
| 第 7 關 ④ | `python demo/finetuning-lora/ask_fused.py` | `MODEL`、`EXAM30` |
| 隱藏關 | `python demo/finetuning-lora/train_full.py`，再 `exam.py` 改 `WHAT = "full"` | 和 train_lora.py 一樣（記憶體約 7 GB） |

`_tools.py` 是共用工具（讀資料、補齊長度、考試、存檔），照抄就好，不用看懂。

## 實測（2026-12-25）

| 0.5B | 不給提示 | 提示詞 | RAG | LoRA 120 步 | 融合→Ollama | 全量 120 步 |
|---|---|---|---|---|---|---|
| 原 6 題 | 0/6 | 3/6 | 1/6 | 6/6 | 6/6 | 3/6 |
| 30 題 | 0/30 | 19/30 | 4/30（4-learn 3/30） | 26/30 | 26/30 | 17/30 |

- 第 3 關 RAG 用第 12 講的 embedding（gemini-embedding-001）只比「留言」那段，找最像的 3 筆：30 題全部找對（3 筆裡多數是正確代碼），但 0.5B 看了正確範例還是只對 3～4 題，會自己編 LIB-TA、LIB-101 這種代碼。缺的不是資料，是行為。
- 沒設定 EMBED_MODEL 或 embedding 叫不動時，compare.py 印說明並跳過第 3 關。NVIDIA 的 nemotron-3.5-embed-1b 在 2026-12-25 回 400。
- 4B（qwen3:4b-instruct，Ollama）30 題：不給提示 0、提示詞 28、RAG 28（6 題全對）。
- train_lora.py 120 步：老師 Mac（M4 Pro）CPU 29 秒；4-learn（Linux 4 核）約 5 分鐘；記憶體約 3 GB。修正貼 1,466,368 個數字（0.296%）、5,879,992 bytes。
- train_full.py 120 步：Mac CPU 101 秒、記憶體約 7 GB、存檔 1,976,163,472 bytes。

### 修正貼 146.6 萬個數字怎麼來的

Qwen2.5-0.5B 有 24 層，每層 7 張表。修正貼＝兩張細長表，大小 r ×（輸入＋輸出）：

| 表 | 原表 | 修正貼（r=8） |
|---|---|---|
| q_proj、o_proj | 896 × 896 | 各 14,336 |
| k_proj、v_proj | 896 × 128 | 各 8,192 |
| gate_proj、up_proj、down_proj | 896 × 4864 | 各 46,080 |
| 一層 | 14,909,440 | 183,296 |
| × 最後 8 層 | | **1,466,368** |

## 第 7 關為什麼要融合

Ollama 0.40.22 實測：`ADAPTER` 外掛修正貼 → `Error: LoRA adapters are no longer supported`；融合後的資料夾直接 `FROM` → `unsupported ... architecture`。
所以先 `merge.py` 把修正貼印進原模型，再 `to_gguf.py` 轉成 GGUF（`--outtype f16` 不壓縮），`to_ollama.py` 匯入。

## workshop

- `corpses/l14c/clean_data.py`：考題那關少了 `continue` → 25 筆、和 train.jsonl 對不上。
- `corpses/l14d/to_ollama.py`：lib-lora 的 Modelfile 指到原模型 → `ollama list` 兩個 ID 一樣、考 0/6。
