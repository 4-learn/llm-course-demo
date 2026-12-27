# Langflow 版流程（核心第 16～27 講、選修 E11～E12）

每個流程都和同一講的 Python 範例做同一件事，用同一組案例對照。講義的截圖就是這些流程。

## 安裝與啟動（2026-12-18 在 4-learn 實測：Ubuntu、uv 0.14.0、Python 3.12.3）

```bash
curl -LsSf https://astral.sh/uv/install.sh | sh          # 一次：安裝 uv
mkdir langflow-course && cd langflow-course
uv venv --python 3.12 .venv
uv pip install --python .venv "langflow==1.14.1"          # 虛擬環境約 1.9 GB
```

`.env`（1.13 起預設要登入；密碼自己設，不要 commit）：

```
DO_NOT_TRACK=true
LANGFLOW_AUTO_LOGIN=false
LANGFLOW_SUPERUSER=teacher
LANGFLOW_SUPERUSER_PASSWORD=（自己設）
# 第 25 講要連本機假服務才需要；只放行 127.0.0.1，不要關掉 SSRF 防護
LANGFLOW_SSRF_ALLOWED_HOSTS=127.0.0.1
```

```bash
.venv/bin/langflow run --env-file .env --port 7860      # 第一次啟動要等幾分鐘
```

瀏覽器開 http://127.0.0.1:7860 → 右上 **New Flow** 旁的上傳鈕，或把 `flows/*.json` 拖進 Projects 匯入。

## 接模型（不把金鑰寫進流程檔）

- **雲端 NVIDIA**：Settings → Model Providers → **OpenAI Compatible**，Base URL 填 `https://integrate.api.nvidia.com/v1`、API Key 填自己的金鑰。Agent、Language Model、Smart Router、Structured Output 的模型選單就會出現 `nvidia/nemotron-3.5-lightning-30b-a3b`。
- **OpenAI 元件**（`smoke_nvidia`、`e12_cloud_local`）：Settings → Global Variables 建一個 Credential 變數 `NVIDIA_API_KEY`。
- **地端 Ollama**（`e12_cloud_local`）：Ollama 元件預設 `http://localhost:11434`、模型 `qwen3:4b-instruct`（第 13 講已下載）。

## 流程清單

| 檔案 | Langflow 裡的名稱 | 講次 | 主要元件 | 對照的 Python 範例 |
| --- | --- | --- | --- | --- |
| `l16_rule_table.json` | L16 規則表分流 | 16 | If-Else ×2 | `demo/workflow-graph/route_table.py` |
| `l16_exit_answer.json` | L16 分流之後，接上回答 | 16 | If-Else → Prompt Template → Language Model（退貨出口）；**Case True 留空**才會把原問題往下送 | — |
| `l17_smart_router.json` | L17 Smart Router：讓模型分類 | 17 | Smart Router（兩條路線＋Include Else Output）；退貨 → Prompt Template＋Language Model（活回覆，Route Message 留空）、訂單 → 固定字、Else → Prompt Template 罐頭訊息（不經模型） | `demo/model-routing/route_compare.py` |
| `l18_agent_tool.json` | L18 Agent＋查證工具 | 18 | Agent＋自訂元件工具 | `demo/verified-answer/answer.py` |
| `l19_agent_api.json` | L19 Agent 呼叫自己的 API | 19 | Agent＋呼叫 FastAPI 的自訂工具 | `demo/safe-tool/order_service.py` |
| `l20_rag_vector.json` | L20 知識庫 RAG（向量＋附來源） | 20 | Embedding Model → 自訂向量檢索（取最新版）→ Prompt Template → Language Model | `demo/source-aware-search/kb_search.py`、`ask_model.py` |
| `l20_rag_sources.json` | L20 知識庫 RAG（附來源） | 20（舊：關鍵字版） | 自訂檢索 → Prompt Template → Language Model | `demo/source-aware-search/ask_model.py` |
| `l21_split_nodes.json` | L21 拆節點：清理→分類 | 21 | 自訂元件 normalize → If-Else ×3 | `demo/split-workflow-steps/nodes.py` |
| `l22_smart_router.json` | L22 Smart Router：模型分類 | 22 | Smart Router（開 Include Else Output） | `demo/question-routing/llm_route.py` |
| `l22_exit_answers.json` | L22 加碼：出口後面接回答 | 22 | Smart Router → 退貨庫接檢索＋Prompt＋模型、訂單庫接 Agent＋查訂單 | `demo/source-aware-search/ask_model.py`、`demo/safe-tool/order_service.py` |
| `l23_loop.json` | L23 Loop：逐項處理子問題 | 23 | Loop | `demo/iterate-subquestions/iterate_check.py` |
| `l24_structured_output.json` | L24 抽資料物件＋驗證＋模板 | 24 | Structured Output → 驗證＋模板 | `demo/template-transform/validate_render.py` |
| `l25_api_request.json` | L25 API Request＋檢查 | 25 | 內建 API Request | `demo/http-get/fetch_event.py` |
| `l26_aggregate.json` | L26 兩條分支聚合 | 26 | 兩條分支 → 聚合 | `demo/aggregate-branches/merge_contract.py` |
| `l27_chat_entry.json` | L27 對話入口 | 27 | 對話入口＋Playground | `demo/chat-routing/chat_reply.py` |
| `e11_cascade.json`／`e11_cascade_gt_bug.json` | E11 級聯：HIGH 用 ≥／E11 級聯：HIGH 用 > | 選修 E11 | If-Else 級聯（≥ 與故意寫錯的 >） | `demo/cascade-flow/compare.py`、`what_if.py` |
| `e12_cloud_local.json` | E12 雲地分流 | 選修 E12 | If-Else → Ollama／OpenAI 元件 | `demo/cloud-local-split/route.py` |
| `smoke_nvidia.json` | LLM 冒煙測試：NVIDIA Build | — | OpenAI 元件接 NVIDIA 冒煙測試 | — |

第 19 講先開 `python -m uvicorn --app-dir demo/safe-tool order_service:app --port 8018`（需 `fastapi==0.128.0`、`uvicorn==0.40.0`）；第 25 講先開 `python demo/http-get/fake_service.py`（8024）。

## 把流程當 MCP 工具（第 19 講）

Projects → **MCP Server** 分頁 → **Edit Tools** 勾選流程、改工具名稱與說明；**Auth** 選 API Key；**JSON** 分頁複製網址（結尾 `/streamable`）。

```bash
# .env 加兩行（見 .env.example 的 Langflow 段）：
#   LANGFLOW_API_KEY=sk-...
#   LANGFLOW_MCP_URL=https://langflow.jiabali.cc/api/v1/mcp/project/<專案ID>/streamable
python demo/langflow/mcp_client.py
```

【實測】2026-12-19，4-learn，Langflow 1.14.1、mcp 2.4.0：`l16_rule_table` 設成工具 `route_customer_question`，`list_tools` 列出 1 個工具，三句呼叫結果和 Playground 相同；沒帶金鑰 HTTP 401、帶金鑰 200。

## L22 加碼：分流出口後面接回答

`l22_exit_answers.json`：第 22 講 Smart Router 分流後，退貨庫接第 20 講的知識庫檢索＋Prompt＋模型，訂單庫接第 19 講的 Agent＋查訂單工具。退貨庫、訂單庫的 Route Message 要留空，Smart Router 才會把原問題往下送。

需要 NVIDIA 模型（全域變數）與 `order_service`（8018）。【實測】2026-12-20，老師的 Langflow 1.13.2：「退貨要幾天？」→「退貨須在商品到貨後10天內進行。[KB-01 v2]」；「幫我查訂單 ORD-1001」→ Agent 呼叫查訂單 →「訂單 ORD-1001 目前為配送中。[200]」；「你們週末有開嗎？」→ 未知 →「人工確認：不知道是哪一類」（另跑 5 次都走未知）。

## 自動檢查（不呼叫模型的 7 個流程）

```bash
# .env 填 LANGFLOW_URL、LANGFLOW_API_KEY（見 .env.example 的 Langflow 段）
python demo/langflow/check_flows.py  # 匯入 → 跑固定案例 → 刪掉
```

2026-12-18 在 4-learn（Langflow 1.14.1）實測 **18/18 ✓**。

## 實作時踩到的坑（都寫進講義）

- nemotron 會先思考：`max_tokens` 太小（2048）時第 20 講回覆是空的，改 4096 才正常。
- Smart Router 沒開 **Include Else Output** 時，模型答不出合法路線就「沒有任何輸出」。
- 內建 API Request 把逾時、連不上都報成 `status_code: 500`；要看有沒有 `error` 欄位。
- Structured Output 會自己補值：「費用之後再說」被填成 `amount: 0`，格式驗證照樣通過。

## workshop：corpses/l16b（第 16 講）

`corpses/l16b/l16_exit_answer_broken.json` 匯入後名稱是「L16 分流之後，接上回答（壞掉的）」。只壞一個地方：第一個 If-Else 的 **Case True 還填著「退貨說明」**，所以往下送的不是客人的問題，而是「退貨說明」四個字；模型每次都把整段退貨規定背一遍，問「退貨可以換別的顏色嗎？」也一樣（應該回「這要請專人確認」）。

【實測】2026-12-26 老師的 Langflow 1.13.2、nvidia/nemotron-3.5-lightning，同 4 句各跑 3 輪：
- 好的：「退貨要幾天？」→ 十日內；「退貨要自己付運費嗎？」→ 客人負擔；「可以退到信用卡嗎？」「可以換別的顏色嗎？」→ 這要請專人確認（3 輪都一樣）
- 壞的：4 句 3 輪都回整段規定（十日內、保留發票、運費客付）

## workshop：corpses/l17（第 17 講）

`corpses/l17/l17_smart_router_broken.json`：Smart Router 的 **Include Else Output 沒打開**。模型回不出兩條路線時，流程**沒有任何輸出**（「嗨」「你們週末有開嗎？」實測 3 輪都空白）。打開後多一個 Else 出口，接 Prompt Template（Template：您的問題「{question}」需要專人回答。請留下您的姓名和電話（或 Email），我們會在一個工作天內回覆您。）再接 Chat Output。注意：Smart Router 的 Override Output 會取代「所有」路線的輸出，不能拿來只改 Else（2026-12-26 實測）。

【實測】2026-12-26，修好的版本 6 句 × 3 輪：我要退款、商品不想要了 → 退貨說明；東西寄到哪了？、我的訂單到哪了？ → 訂單查詢；你們週末有開嗎？、嗨 → 罐頭訊息（請留下聯絡資訊）。3 輪結果相同。

### 第 17 講：活判斷、死回覆（2026-12-26 實測，老師 Langflow 1.13.2、nemotron）

- 修好的版本 6 句 × 3 輪：我要退款、商品不想要了 → 退貨規定（3/3）；退貨運費誰付？ → 運費由客人負擔（3/3）；換別的顏色？ → 這要請專人確認（3/3，其中 1 次前面多附規定）；東西寄到哪了？ → 訂單查詢；嗨 → 罐頭訊息。
- 錯誤：退貨的 Route Message 填了「退貨說明」→ 模型看不到原問題，「換顏色」也回整段規定（2 輪）。
- 錯誤：Else 後面也接 Language Model → 罐頭訊息被當成指令，「你好阿」回「我是 Nemotron……不會收集個人資料」（2 輪）。
- 退貨 Template 若寫「只根據規定回答」，模型會把「我要退款」當成規定沒寫（3/3 回這要請專人確認）；改成「客人想退貨或退款時，告訴他退貨規定」後 3/3 正常。

## 自訂元件原始碼（講義超連結用）

`components/` 裡是講義要學生貼進 New Custom Component 的完整程式，和對應流程檔內嵌的程式相同：

- `event_time.py`：第 18 講「查活動時間」
- `kb_search_vector.py`：第 20 講「知識庫檢索（向量）」（與 flows/l20_rag_vector.json 內嵌程式相同）
- `kb_search.py`：第 22 講「知識庫檢索」（關鍵字版，與 flows/l22_exit_answers.json 內嵌程式相同）
- `esp32_camera.py`：第 2 份綜合作業「ESP32 拍照」（Agent 工具；流程 flows/hw_esp32_camera.json）
- `normalize.py`：第 21 講「清理空白」
- `loop_check.py`、`loop_lookup.py`、`loop_summary.py`：第 23 講「拆清單＋檢查」「查一項」「匯整」（與 flows/l23_loop.json 內嵌程式相同；匯整改成不用 lambda）（與 flows/l21_split_nodes.json 內嵌程式相同）
- `order_lookup.py`：第 19 講「查訂單」（requests 呼叫 8018 的 order_service；網址、使用者 U01 寫死在程式裡）

【實測】2026-12-26 老師 Langflow 1.13.2：兩個元件都通過驗證。L19 流程 3 句 × 2 輪：ORD-1001 → 配送中 (HTTP 200)、ORD-1002 → 查無此訂單 (HTTP 404)、「ord 1001 到哪了」→ 配送中 (HTTP 200)；order_service 紀錄每句都有一次 GET。

### 第 19 講 MCP（2026-12-26 實測，老師 Langflow 1.13.2）

課程專案 MCP Server 分頁只開放「L16 規則表分流」，Tool name `route_customer_question`。`mcp_client.py`（requests 版：POST JSON 到 /streamable，不用另裝 MCP 套件）：三句結果為退貨說明／訂單查詢／人工確認；沒帶金鑰 HTTP 401、帶金鑰 HTTP 200。

### L22 加碼與第 2 份綜合作業（2026-12-27 實測，老師 Langflow 1.13.2、nemotron）

- `l22_exit_answers.json`：查訂單元件改 requests 版、Agent Max Tokens 4096。三句 × 2 輪：退貨要幾天？→ 十日內 [KB-01 v2]；幫我查訂單 ORD-1001 → 配送中、HTTP 200；你們週末有開嗎？→ 1 輪原句、1 輪「人工確認：不知道是哪一類」（模型分類每次可能不同）。
- `hw_esp32_camera.json`（假 ESP32 開在 8032）：4 句 × 3 輪，12 次中 10 次正確；1 次空白回覆、1 次「現在幾點？」也去拍照（模型判斷會錯，所以工具要擋白名單）。假 ESP32 紀錄 size=small／large 與句子相符。
- MCP 加碼：HW 流程開成工具 esp32_camera，`LANGFLOW_MCP_TOOL=esp32_camera python demo/langflow/mcp_client.py "幫我拍一張"` → 拍好、HTTP 200（測完已關回只開 L16）。

### 第 23 講 Loop（2026-12-27 實測，老師 Langflow 1.13.2）

三個元件都通過驗證。「交通；住宿」→ 成功 1／處理 2，略過 0；「交通；夜市；住宿；美食；天氣」→ 成功 2／處理 3，略過 2；只打空白 → 停在檢查（請補充想查詢的問題）。
