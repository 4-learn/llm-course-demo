# 第 14 講：在 Mac 上實作 LoRA 微調

將合成的圖書館櫃台留言分到三類：`LIB-A` 借書、`LIB-B` 還書、`LIB-C` 預約。這組代碼是虛構的館內規則，不在提示詞中公布。目標是觀察小模型有沒有從範例學到這組規則，不是測試通用分類能力。

## 1. 準備環境

以下指令在 repo 根目錄執行。教師示範環境：Apple M4 Pro／24 GB、macOS 27.0.1、Python 3.13.7。其他 Mac 版本、Windows 與 Linux 未驗證此固定套件組合。不能安裝 MLX 的學員，仍可用一般 Python 跑資料檢查，再跟著教師觀察訓練和重測結果。

```bash
python3.13 -m venv .venv-lora
source .venv-lora/bin/activate
python -m pip install -r demo/finetuning-lora/requirements.txt
```

此範例不用 API key、不需 Ollama。安裝套件及下載公開模型需要網路；訓練與評估使用已下載的本機權重，不呼叫模型 API。模型權重約 988 MB，另需安裝套件和存放訓練產物的空間。

## 2. 依序操作

```bash
python demo/finetuning-lora/run.py check
python demo/finetuning-lora/run.py download
python demo/finetuning-lora/run.py base
python demo/finetuning-lora/run.py train
python demo/finetuning-lora/run.py adapter
```

- `check`：驗證 JSONL、角色、代碼與筆數，用集合拒絕三份資料之間完全相同的題目。`train` 24 筆用來學習，`valid` 3 筆供訓練過程觀察，`test` 6 筆只用來比較前後，不用來調設定。無需裝 MLX 即可跑 `check`。
- `download`：把固定版本的 `Qwen/Qwen2.5-0.5B-Instruct` 存到 `.lora14/model/`。
- `base`：先用原模型考 6 題。程式只把 `user` 訊息給模型，`assistant` 標準答案只用於評分。
- `train`：用 MLX-LM 跑 360 步，凍結基礎權重，將 LoRA 產物寫到 `.lora14/adapter/`。`adapters.safetensors` 是權重，`adapter_config.json` 是載入它需要的設定；保留整個目錄。若要重跑，可把原 `adapter/` 改名備份再跑 `train`（不需再次下載模型）。
- `adapter`：用同一基礎模型加上 adapter，以相同題目、提示詞和生成設定再考一次。

## 3. 看結果

2026-12-18 在上述 Mac 用正式 demo 重跑：訓練指令約 38 秒（不含安裝與下載）；可訓練參數約 0.297%；adapter 權重 5,877,296 bytes。比較以去除頭尾空白後的代碼完全相符計分：原模型 **0/6**，載入 adapter **6/6**。

這是少量合成資料、特定模型及設定的結果，不代表微調一定有效、能提升通用能力，或比在提示詞中直接列出代碼表更合適。若改過訓練設定，請在 `valid` 上觀察；不要反覆用 `test` 選設定。注意：這組資料檢查只能找出完全相同的題目，無法找出所有語意近似的題目。
