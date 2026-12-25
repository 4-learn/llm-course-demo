# 第 14 講：教小模型學會館內代碼——LoRA 闖關（Windows、Linux、Mac 都能跑）

## 主線：跨平台（2026-12-25 實測）

只要 repo 根目錄的 `requirements.txt`（含 torch、transformers、peft、sentencepiece），不需要 MLX、不需要顯卡。

```bash
python demo/finetuning-lora/compare.py --cpu --exam30   # 第 1～3 關：直接問、提示詞、RAG
python demo/finetuning-lora/clean_data.py               # 第 4 關：體檢資料
python demo/finetuning-lora/run.py check
python demo/finetuning-lora/run.py download             # 下載原模型（不用 MLX）
python demo/finetuning-lora/run_cpu.py base             # 第 5 關：先考原模型
python demo/finetuning-lora/run_cpu.py train            # 第 5 關：訓練 LoRA，預設 120 步
python demo/finetuning-lora/run_cpu.py adapter --exam30 # 第 6 關：重考
python demo/finetuning-lora/run_cpu.py merge            # 第 7 關 ①：融合
python demo/finetuning-lora/fuse.py gguf                # 第 7 關 ②：轉 GGUF
python demo/finetuning-lora/fuse.py ollama              # 第 7 關 ③：匯入 Ollama
python demo/finetuning-lora/ask_fused.py --exam30       # 第 7 關 ④：OpenAI SDK 考試
python demo/finetuning-lora/run_cpu.py train-full       # 隱藏關：全量微調（記憶體約 7 GB）
python demo/finetuning-lora/run_cpu.py full --exam30
```

| 0.5B，CPU | 不給提示 | 提示詞 | RAG | LoRA 120 步 | 融合→Ollama | 全量微調 120 步 |
|---|---|---|---|---|---|---|
| 原 6 題 | 0/6 | 3/6 | 2/6 | 6/6 | 6/6 | 3/6 |
| 30 題 | 0/30 | 19/30 | 4/30 | 26/30 | 26/30 | 17/30 |

- 第 1～3 關、LoRA 步數表：4-learn（Linux x86_64、4 核、7.8 GB）。LoRA 120 步約 5 分鐘、記憶體約 3.2 GB；換 seed 7：6/6、25/30。
- 融合→Ollama、全量微調：老師 Mac 的 CPU（M4 Pro）。LoRA 120 步 28 秒；全量 120 步 86 秒、記憶體最高約 7.0 GB、存檔 1.98 GB——8 GB 筆電不建議跑隱藏關，看老師示範。
- CPU 和 Apple GPU 數值有細微差別：RAG 在 MLX 是 13/30、CPU 是 4/30，排序不變。

## 選看：Mac 加速（MLX，只有 Apple Silicon）

下面原本的 MLX 流程仍可用，360 步約 36 秒、30 題 27/30。


將合成的圖書館櫃台留言分到三類：`LIB-A` 借書、`LIB-B` 還書、`LIB-C` 預約。這組代碼是虛構的館內規則，不在提示詞中公布。目標是觀察小模型有沒有從範例學到這組規則，不是測試通用分類能力。

## 1. 準備環境

以下指令在 repo 根目錄執行。教師示範環境：Apple M4 Pro／24 GB、macOS 27.0.1、Python 3.13.7。2026-12-19 在同一個 `.venv` 裝好課程 `requirements.txt` 再裝本檔套件，`pip check` 無衝突，`check`→`adapter` 全流程 0/6 → 6/6。其他 Mac 版本、Windows 與 Linux 未驗證此固定套件組合。不能安裝 MLX 的學員，仍可用一般 Python 跑資料檢查，再跟著教師觀察訓練和重測結果。

```bash
source .venv/bin/activate                              # 沿用課程第一講建立的 .venv
pip install -r demo/finetuning-lora/requirements.txt   # 只多裝 MLX 這幾個套件
```

此範例不用 API key、不需 Ollama。安裝套件及下載公開模型需要網路；訓練與評估使用已下載的本機權重，不呼叫模型 API。模型權重約 988 MB，另需安裝套件和存放訓練產物的空間。

## 2. 依序操作

```bash
python demo/finetuning-lora/clean_data.py      # 第 4 關：原始 31 行體檢，留下的就是 train.jsonl
python demo/finetuning-lora/run.py check
python demo/finetuning-lora/run.py download
python demo/finetuning-lora/run.py base
python demo/finetuning-lora/run.py train
python demo/finetuning-lora/run.py adapter
python demo/finetuning-lora/run.py train-full   # 全量微調：同資料、同步數，改整個模型
python demo/finetuning-lora/run.py full
python demo/finetuning-lora/compare.py          # 同一任務：不給提示、提示詞、RAG、LoRA 各做一次
python demo/finetuning-lora/compare.py --exam30 # 改考 30 題加考集（exam30.jsonl）
python demo/finetuning-lora/run.py adapter --exam30
```

- `clean_data.py`：讀 `raw.jsonl`（31 行，混進 7 種錯誤：壞 JSON、不是物件、空 messages、缺答案、非館內代碼、重複、考題混入），留下 24 筆，並比對和 `train.jsonl` 一模一樣。workshop 壞版在 `corpses/l14c/`。
- `exam30.jsonl`：另外寫的 30 題（每類 10 題），和 train／valid／test 都不重複，只拿來加考，不參與訓練和挑設定。6 題太少，多考 30 題比較看得出差異。

- `check`：驗證 JSONL、角色、代碼與筆數，用集合拒絕三份資料之間完全相同的題目。`train` 24 筆用來學習，`valid` 3 筆供訓練過程觀察，`test` 6 筆只用來比較前後，不用來調設定。無需裝 MLX 即可跑 `check`。
- `download`：把固定版本的 `Qwen/Qwen2.5-0.5B-Instruct` 存到 `.lora14/model/`。
- `base`：先用原模型考 6 題。程式只把 `user` 訊息給模型，`assistant` 標準答案只用於評分。
- `train`：用 MLX-LM 跑 360 步，凍結基礎權重，將 LoRA 產物寫到 `.lora14/adapter/`。`adapters.safetensors` 是權重，`adapter_config.json` 是載入它需要的設定；保留整個目錄。若要重跑，可把原 `adapter/` 改名備份再跑 `train`（不需再次下載模型）。
- `adapter`：用同一基礎模型加上 adapter，以相同題目、提示詞和生成設定再考一次。
- `train-full`／`full`：全量微調（`--fine-tune-type full`，所有層）。其他設定和 LoRA 相同，產物寫到 `.lora14/full/`（約 716 MB）。
- `compare.py`：同 6 題、同一個 0.5B 模型，分別用「代碼表寫進提示詞」「找最像的 3 筆訓練資料當範例（RAG）」「LoRA adapter」回答；加 `--ollama qwen3:4b-instruct` 改用第 13 講較大的模型比提示詞和 RAG。

## 3. 看結果

2026-12-18 在上述 Mac 用正式 demo 重跑：訓練指令約 38 秒（不含安裝與下載）；可訓練參數約 0.297%；adapter 權重 5,877,296 bytes。比較以去除頭尾空白後的代碼完全相符計分：原模型 **0/6**，載入 adapter **6/6**。

### 全量微調 vs. LoRA（2026-12-19，同一台 Mac、同資料、同 360 步、同學習率 1e-4）

| | LoRA | 全量微調 |
| --- | --- | --- |
| 可訓練參數 | 1.466M（0.297%） | 357.9M（72.4%；MLX-LM 的 full 不含詞嵌入表） |
| 訓練時間 | 約 36 秒 | 約 66 秒 |
| 峰值記憶體（`/usr/bin/time -l`） | 約 0.71 GB | 約 1.13～1.28 GB |
| 產物 | 5,877,296 bytes | 715,826,432 bytes |
| 6 題重考 | **6/6** | **2/6**（6 題全回 LIB-C） |

全量微調另試學習率 1e-5、2e-5（以 `valid` 選設定）：`valid` 都只有 1/3、`test` 3/6。24 筆資料要改 3.6 億個參數，太容易把模型練歪；LoRA 只動一小塊，在少量資料時反而穩。這是本資料、本設定的結果，不代表全量微調一定比較差。

### 同一任務三種做法（`compare.py`，2026-12-19）

| 模型 | 不給提示 | 代碼表寫進提示詞 | RAG（3 筆範例） | LoRA |
| --- | --- | --- | --- | --- |
| Qwen2.5-0.5B（MLX） | 0/6 | 3/6 | 2/6 | **6/6** |
| qwen3:4b-instruct（Ollama） | 0/6 | **6/6** | 5/6 | 無法掛 adapter |

小模型記不住寫在提示詞裡的規則，微調才補得起來；換成大一點的模型，直接把規則寫進提示詞就 6/6，不必訓練。先試提示詞和 RAG，不夠才微調。

這是少量合成資料、特定模型及設定的結果，不代表微調一定有效、能提升通用能力，或比在提示詞中直接列出代碼表更合適。若改過訓練設定，請在 `valid` 上觀察；不要反覆用 `test` 選設定。注意：這組資料檢查只能找出完全相同的題目，無法找出所有語意近似的題目。

## 4. 加考 30 題（2026-12-25 老師 Mac 實測）

| 0.5B | 不給提示 | 提示詞 | RAG | LoRA | 全量微調 |
|---|---|---|---|---|---|
| 原 6 題 | 0/6 | 3/6 | 2/6 | 6/6 | 2/6 |
| 加考 30 題 | 0/30 | 19/30 | 13/30 | 27/30 | 12/30 |

qwen3:4b-instruct（Ollama）加考 30 題：不給提示 0/30、提示詞 28/30、RAG 24/30。
LoRA 換 seed 重訓（7、123）：原 6 題 5/6、6/6；加考 30 題 25/30、27/30。LoRA 約九成，不是每次滿分。

## 5. 沒有 Mac：第 1～3 關用 CPU 跑（2026-12-25 4-learn 實測）

`mlx_lm` 只能在 Apple Silicon Mac 上用，Linux／Windows 會出現 `ModuleNotFoundError: No module named 'mlx_lm'`。
第 1～3 關不用訓練，可以改用第 03 講裝好的 `transformers`，同一個 0.5B 模型在 CPU 上跑：

```bash
python demo/finetuning-lora/compare.py --cpu            # 原 6 題
python demo/finetuning-lora/compare.py --cpu --exam30   # 30 題
```

| CPU 0.5B（4-learn，Linux x86_64，Python 3.12.3） | 不給提示 | 提示詞 | RAG |
|---|---|---|---|
| 原 6 題 | 0/6 | 3/6 | 2/6 |
| 30 題 | 0/30 | 19/30 | 4/30 |

原 6 題、不給提示、提示詞都和 Mac 一樣；RAG 30 題 Mac 是 13/30、CPU 是 4/30：CPU 和 Apple GPU 算出的數字有細微差別，RAG 提示詞比較長，小模型容易被帶歪（實測會編出 `LIB-1`、`LIB-MAX` 這類代碼）。排序不變：都比 LoRA 差很多。
30 題在 CPU 約 1.5～2 分鐘一種做法。第 5～6 關（訓練、重考）仍需要 Mac，請看教師實跑。

## 6. 第 7 關：融合，交給 Ollama 跑（2026-12-25 老師 Mac 實測）

外掛修正貼只能在 MLX 裡用。Ollama 0.40.22 實測三種失敗：
- `ollama create` 加 `ADAPTER .lora14/adapter` → `Error: LoRA adapters are no longer supported`
- 融合後的 safetensors 直接匯入 → `Error: unsupported MLX architecture: model "Qwen2ForCausalLM"`
- `mlx_lm.fuse --export-gguf` → `ValueError: Model type qwen2 not supported for GGUF conversion.`

可行的路：MLX 融合 → llama.cpp 轉 GGUF → Ollama 匯入 → OpenAI SDK 呼叫。

```bash
python demo/finetuning-lora/fuse.py fuse      # ① 融合（約 2 秒）→ .lora14/fused/（953 MB）
python demo/finetuning-lora/fuse.py gguf      # ② 轉 GGUF（約 9 秒，兩個）→ lib-lora.gguf、lib-base.gguf（各 994 MB）
python demo/finetuning-lora/fuse.py ollama    # ③ 匯入 Ollama → lib-lora、lib-base
python demo/finetuning-lora/ask_fused.py           # OpenAI SDK 考原 6 題
python demo/finetuning-lora/ask_fused.py --exam30  # 30 題
python demo/finetuning-lora/ask_fused.py --base    # 對照：原模型
```

- ② 第一次會用 git 只下載 llama.cpp 的 `conversion/`、`gguf-py/` 兩個資料夾（約 5 MB），放在 `.lora14/llama.cpp/`，不用另外 pip 安裝。用 `f16` 不壓縮，分數和 MLX 掛修正貼相同。
- 實測：lib-lora 原 6 題 6/6、30 題 27/30（和 MLX 一樣）；lib-base 0/6、0/30。
- workshop：`corpses/l14d/fuse.py` 只壞一處，`ollama list` 裡 lib-lora 和 lib-base 的 ID 一樣，lib-lora 考 0/6、0/30。

## 7. 沒有 Mac：用 CPU 練 LoRA（run_cpu.py，2026-12-25 4-learn 實測）

和 run.py 同一份資料、同一個模型、同樣的 LoRA 設定（rank 8、最後 8 層、7 種投影層、scale 20、只對答案算 loss、Adam lr 1e-4、batch 3），改用 Hugging Face `peft` 在 CPU 上訓練。repo 根目錄的 `requirements.txt` 已含 `peft`、`sentencepiece`。

```bash
python demo/finetuning-lora/run.py check
python demo/finetuning-lora/run.py download        # 這兩步不用 MLX
python demo/finetuning-lora/run_cpu.py base         # 原模型 0/6
python demo/finetuning-lora/run_cpu.py train        # 預設 120 步 → .lora14/adapter-cpu/
python demo/finetuning-lora/run_cpu.py adapter      # 重考（--exam30 考 30 題）
python demo/finetuning-lora/run_cpu.py merge        # 第 7 關：融合 → .lora14/fused/
python demo/finetuning-lora/fuse.py gguf            # 之後和 Mac 相同
python demo/finetuning-lora/fuse.py ollama
```

步數取捨（4-learn：Linux x86_64、4 核 CPU、7.8 GB；可訓練 0.296%、修正貼 5,879,992 bytes、記憶體最高約 3.2 GB）：

| 步數 | seed | 訓練時間 | 原 6 題 | 30 題 |
|---|---|---|---|---|
| 60 | 42 | 226 秒 | 3/6 | 19/30 |
| **120（預設）** | 42 | 286 秒 | 6/6 | 26/30 |
| 120 | 7 | 269 秒 | 6/6 | 25/30 |
| 180 | 42 | 426 秒 | 6/6 | 28/30 |
| 360 | 42 | 866 秒 | 6/6 | 28/30 |

60 步不夠；120 步約 5 分鐘就有九成左右，適合上課。時間多可用 `--steps 180`。Mac（MLX）360 步約 36 秒、30 題 27/30。

**老師 Mac 也用 run_cpu.py 走完全程**（只裝 requirements.txt、沒有 MLX 的乾淨 venv，2026-12-25）：base 0/6；train 120 步 28 秒、6/6、26/30；merge 3.2 秒；fuse.py gguf 12.6 秒；fuse.py ollama 匯入；ask_fused.py（OpenAI SDK → Ollama）lib-lora 6/6、26/30，lib-base 0/30。CPU 版練出的模型在 Ollama 上分數和 transformers 重考相同。
