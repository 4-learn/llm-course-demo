# 這具壞了：corpses/l17（第 17 講 workshop）

匯入 `l17_smart_router_broken.json`，Langflow 裡的名稱是「L17 Smart Router：讓模型分類（壞掉的）」。

只壞一個地方。修好後要和 `demo/langflow/flows/l17_smart_router.json` 一樣：

| 問題 | 修好後 |
| --- | --- |
| 我要退款 | 退貨規定（Prompt＋模型，字句每次略不同） |
| 商品不想要了 | 退貨規定 |
| 東西寄到哪了？ | 訂單查詢 |
| 嗨 | 您的問題「嗨」需要專人回答。請留下您的姓名和電話（或 Email），我們會在一個工作天內回覆您。（Else → Prompt Template 罐頭訊息） |

【實測】2026-12-26 老師的 Langflow 1.13.2、nemotron-3.5-lightning，6 句 × 3 輪：
壞的版本「你們週末有開嗎？」「嗨」3 輪都**沒有任何輸出**；修好後 3 輪都走 Else，回罐頭訊息請客人留聯絡資訊。
