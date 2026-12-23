# demo/safety-assistant：綜合 Workshop｜工安小幫手

問：「C 區 12 月沒戴安全帽幾次？照規定要怎麼處理？」
小幫手用 **function calling 查違規 Log**，再用 **RAG 找公安規範**，把次數和條文合起來回答。

```
問題 → ① RAG：search_rules 找條文（放進 system）
     → ② function calling：模型要 count_violations → 程式檢查、查 Log
     → ③ 模型用「次數＋條文」回答，附條文編號
```

## 資料（全是合成的）

| 檔案 | 內容 |
| --- | --- |
| `rules.jsonl` | 虛構「鴻安製造」公安規範 10 條，一行一條（和 `rag-taiwan/taiwan_transport.jsonl` 同格式） |
| `violations.csv` | 違規 Log 23 筆：YOLO 偵測影片後的告警（時間、區域、類型、信心值、持續秒數、告警狀態） |

12 月確認過（open）的次數：A 區 2、B 區 4、C 區 7，剛好落在規範第 4、5、6 條的三種處理。
pending_review 待確認的不算（第 7 條）。

## 步驟（在 repo 根目錄執行）

| 步驟 | 指令 | 要 API key 嗎 |
| --- | --- | --- |
| 1 查 Log | `python demo/safety-assistant/step1_log.py` | 不用 |
| 2 RAG 找條文 | `python demo/safety-assistant/step2_rules.py` | 不用 |
| 3 function calling | `python demo/safety-assistant/step3_tool.py` | 要（.env 的 LLM_*） |
| 4 主程式：工安小幫手 | `python demo/safety-assistant/step4_assistant.py` | 要 |

共用函式都在 `safety_tools.py`。

## 屍體：workshop 要修的程式

`corpses/1`～`corpses/4`：每個資料夾都是 demo 的複製，只壞一個地方。修好後輸出要和 demo 一樣；答案就是 demo 本身。

| 資料夾 | 跑哪一支 | 症狀 |
| --- | --- | --- |
| `corpses/1` | `step1_log.py` | 12 月 A 4、B 6、C 9 次（正確是 2、4、7） |
| `corpses/2` | `step2_rules.py` | 四題全部「資料不足」 |
| `corpses/3` | `step3_tool.py` | 查 C 區一直回錯誤，模型自己編一個數字 |
| `corpses/4` | `step4_assistant.py` | 三區都回答「外包人員」那條，不是照次數處理 |

## 實測（2026-12-23，4-learn，Gemini：gemini-3.5-flash-lite）

- 步驟 1、2 不用模型，每次結果一樣。
- 步驟 3：模型呼叫 `count_violations {"area":"C","month":"2026-12"}` → 7，回答 7 次。
- 步驟 4：A 2 次 → 第 4 條口頭提醒；B 4 次 → 第 5 條重新訓練；C 7 次 → 第 6 條停工半天。
- 模型的用字每次會有點不同；次數和條文編號要一樣。
- Gemini 免費額度一分鐘次數有限，連續跑太多支可能回 429，等一分鐘再跑。
