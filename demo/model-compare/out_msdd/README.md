# 選修 E05／E07：真實照片實測（MSDD 測試集）

- 量測日期：2026-12-15
- 機器：老師的 Mac（Apple M4 Pro 24 GB），Ollama 0.40.22
- YOLO：影像課 `models/defect-best.pt`（yolo11n 練 25 輪、imgsz 320），透過 `demo/cascade-dify/detect_service.py` 的 `/detect` 服務；判定規則：最高信心 ≥ 0.25 → yes
- VLM：`qwen3-vl:8b`（Q4_K_M）

## 資料

- MSDD 金屬表面瑕疵清理版：huggingface.co/datasets/rltjr/metal-surface-defect-v1，revision `4ffb06a9c318`，**CC BY 4.0**
- 原始出處：Roboflow Universe — msdd / msdd-prompt-learning-qjz4o，version 9（CC BY 4.0）
- 使用 **test 分割全部 150 張**：良品 25 張、瑕疵 125 張；30 個零件，與 train 的 239 個零件**沒有重疊**（已用檔名的零件編號比對）
- 真值：標註檔有內容＝瑕疵（yes），空的＝良品（no）；只判「有沒有瑕疵」，不比瑕疵種類、不比框的位置
- 影像本身沒有放進這個 repo（授權要求標示出處，檔案也大）；要重跑請照 `demo/vlm-json-check/ask_vlm_msdd.py` 檔頭下載

## 結果（150 張）

| | 判對 | unknown | 瑕疵抓到（recall） | 良品判對 | 良品被判有瑕疵 | 每張耗時（中位數） |
|---|---|---|---|---|---|---|
| YOLO | 138/150 | 0 | 116/125 | 22/25 | 3 | 12.2 ms |
| VLM（E07 提示詞） | 71/150 | 38 | 63/125 | 8/25 | 9 | 13,417 ms |
| VLM（E05 嚴格提示詞） | 98/150 | 21 | 83/125 | 15/25 | 6 | 14,665 ms |

- E05 嚴格提示詞：**json_valid 150/150**，correct 98/150，unknown 21。
- 「判對」把 unknown 算成沒判對；unknown 另外列。
- 兩種 VLM 提示詞的差別：E05 版列出六種瑕疵名稱，E07 版只說「有沒有瑕疵」。
- 逐張結果：`per_image.csv`（真值、YOLO 判定與信心、兩次 VLM 判定、耗時）。
- 原始回覆：`vlm.json`（E07）、`../../vlm-json-check/msdd/vlm_e05.json`（E05）。

## 限制

- 良品只有 25 張，良品相關的比例誤差很大。
- YOLO 是用同一個資料集的 train 分割訓練的，VLM 沒看過這份資料，比較對 YOLO 有利；這正是「專門模型 vs 通用看圖模型」的對照，不是公平的能力比較。
- 每張只跑一次；VLM 回覆每次可能不同，沒有量重複性。
- 只量「有沒有瑕疵」，沒有量瑕疵種類和位置。
- 前一天在合成圖上的結果（VLM 全回 unknown）保留在 `../out/`，不要和這裡混算。

## 兩張小樣本試跑（不是正式驗證）

`../out_pilot2/`：影像課 `data/defect/ok.jpg`（良品）、`stain.jpg`（污漬）兩張，正式比較之前的試跑。
YOLO 2/2；VLM E07 提示詞 ok.jpg 回 unknown、stain.jpg 判對；E05 嚴格提示詞 2/2。
樣本只有 2 張，不能當成結論。
