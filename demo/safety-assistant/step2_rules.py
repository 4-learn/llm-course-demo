"""步驟 2：RAG 的「找」。問題丟進來，找出相關的公安規範條文。（不用 API key）

在 repo 根目錄執行：
    python demo/safety-assistant/step2_rules.py
"""
import safety_tools as st

questions = ["C 區違規要怎麼處理？",
             "待確認的事件算不算違規？",
             "安全帽多久要更換？",
             "電梯故障怎麼辦？"]

for q in questions:
    hits = st.search_rules(q)
    print("問：", q)
    if len(hits) == 0:
        print("   資料不足：規範裡找不到")          # 找不到就老實說
    for rule in hits:
        print("  ", rule["source"], rule["title"])
