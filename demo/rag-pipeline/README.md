# demo/rag-pipeline：第 12 講，從 8 句客服說明到真的資料

從第 11 講的 embedding 接下去，每支只做一件事。需要 `.env` 的 `LLM_*`、`EMBED_MODEL`，在 repo 根目錄執行：

| 檔案 | 解決什麼問題 |
|---|---|
| `rag_tools.py` | 共用的 `embed`、`cosine`、`ask`（不用單獨執行） |
| `step1_answer.py` | 找到句子了，怎麼變成回答？找 → 放進提示詞 → 答 |
| `step2_source.py` | 它說的是真的嗎？附來源，程式檢查 |
| `step3_chunk.py` | 真的文件太長，先切小塊（不用連網） |
| `step4_index.py` | 每次重算太慢，向量存成 `.rag/index.json` |
| `step5_ask.py "問題"` | 用索引回答真的資料 |
| `step6_eval.py` | 找得準不準？12 題量一次 |

資料：`demo/rag-taiwan/taiwan_transport.jsonl`（51 段中文維基百科，CC BY-SA 4.0）→ 101 塊。

【實測】2027-01-01，4-learn：

| | 第 1 名就對 | 前 3 名裡有 |
|---|---|---|
| text-embedding-3-small | 11/12 | 11/12 |
| gemini-embedding-001 | 12/12 | 12/12 |

Gemini 免費額度暫時用完時，程式會自己等 60 秒。當日 NVIDIA `nemotron-3.5-embed-1b` 回 400，未測。
