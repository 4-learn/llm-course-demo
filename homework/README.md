# 第 2 份綜合作業：用一句話叫 ESP32 拍照（第 16～22 講）

一句話進來 → 判斷要不要拍、要大張還小張 → 呼叫 ESP32 的 /capture → 存檔 → 回一句話。

- 要改：`homework/camera.py` 的 4 個 TODO
- 先開假 ESP32（沒有板子也能做）：`python -m uvicorn --app-dir homework fake_esp32:app --port 8032`
- `.env` 加 `ESP32_URL`、`ESP32_KEY`（見 `.env.example` 的 ESP32 段）
- 對答案：`python homework/check.py`（四項各給 ✓／✗）
- Langflow 版：`demo/langflow/components/esp32_camera.py`（Agent 的工具）、流程 `demo/langflow/flows/hw_esp32_camera.json`
- 有真板子：把 `ESP32_URL` 換成板子（或 tunnel）網址，交一張實拍照當加分

| 任務 | 函式 | 哪一講 |
|---|---|---|
| 1 聽懂要不要拍照 | `want_photo`、`pick_size` | 第 16、22 講 |
| 2 只收白名單參數 | `check_size` | 第 19 講 |
| 3 呼叫 ESP32 拍照、存檔 | `take_photo` | 第 4、19 講 |
| 4 一句話 → 回覆 | `handle` | 第 16、17、22 講 |
