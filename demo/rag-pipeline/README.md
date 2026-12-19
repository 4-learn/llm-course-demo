# demo/rag-pipeline：完整 RAG（切段 → 向量 → 索引 → 檢索 → 評估 → 回答）

用第 12 講的 51 段中文維基（`demo/rag-taiwan/taiwan_transport.jsonl`，CC BY-SA 4.0），把 RAG 每一步都做一次。需要 `.env` 免費線（`LLM_*`、`EMBED_MODEL`）。

```bash
python demo/rag-pipeline/run.py chunk                       # 不用 API：51 段 → 106 塊（每塊最多 120 字）
python demo/rag-pipeline/run.py index                       # 106 塊各算一個向量，存成 .rag/index.json
python demo/rag-pipeline/run.py search "大家說的北車是哪裡？"   # 問題也變成向量，找最像的 3 塊
python demo/rag-pipeline/run.py eval                        # 12 題：關鍵字 vs. 向量，前 3 塊有沒有找到答案所在段落
python demo/rag-pipeline/run.py eval -k 1                   # 只看第 1 名
python demo/rag-pipeline/run.py ask "普悠瑪是什麼意思？"       # 找 3 塊 → 交給模型 → 程式附上來源
```

- 評估題 `questions.jsonl`：12 題，每題標出答案所在段落（`gold`），問法刻意和原文不同。
- 關鍵字對照：把問題切成兩字一組，數在段落中出現幾次（第 12 講的做法再放寬）。

【實測】2026-12-19，4-learn（Ubuntu 24.04），`nvidia/nemotron-3.5-embed-1b`：每塊 2048 維、索引 4.5 MB。

| | 前 3 塊找到 | 第 1 名就對 |
| --- | --- | --- |
| 關鍵字 | 11/12 | 6/12 |
| 向量 | **12/12** | **11/12** |

「阿里山的小火車現在歸哪個單位管？」關鍵字找不到（原文寫「林業及自然保育署所有」，沒有「管」「單位」），向量找得到。相似度分數不能當成「有沒有答案」的開關：12 題第 1 名的分數在 0.303～0.670；資料裡沒有的問題，「鳴日號是什麼？」0.221、「台東有什麼好玩？」0.263，但「高雄有哪些夜市？」0.323，比一題有答案的（0.303）還高。所以要靠提示詞要求「資料沒有就回資料不足」，並由程式附上來源讓人查證；`ask` 問鳴日號時，模型回「資料不足」。
