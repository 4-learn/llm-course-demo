"""本地關鍵字檢索：一次查很多個詞，附上正確答案自己對。

在 repo 根目錄執行：
    python demo/rag-retrieval/keyword_many.py
"""
docs = ["蘋果是水果。", "茶可以熱飲或冷飲。", "香蕉通常是黃色。"]


def search(query):
    # 留下「查詢字有出現在句子裡」的那些句子
    return [doc for doc in docs if query in doc]


# 每一組：(查詢字, 應該找到幾筆)
cases = [("蘋果", 1), ("香蕉", 1), ("鳳梨", 0), ("冷泡", 0)]

for query, expected in cases:
    hits = search(query)
    mark = "✓" if len(hits) == expected else "✗"
    print(f"{mark} {query}：{hits}（應該 {expected} 筆）")
