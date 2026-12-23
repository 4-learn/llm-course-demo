"""步驟 4（主程式）：工安小幫手。RAG 找條文 ＋ function calling 查 Log，一起回答。

需要 .env 的 LLM_*（NVIDIA、Gemini、OpenAI 都可以）。在 repo 根目錄執行：
    python demo/safety-assistant/step4_assistant.py
"""
import safety_tools as st

client = st.make_client()
questions = ["A 區 2026 年 12 月沒戴安全帽幾次？照規定要怎麼處理？",
             "B 區 2026 年 12 月沒戴安全帽幾次？照規定要怎麼處理？",
             "C 區 2026 年 12 月沒戴安全帽幾次？照規定要怎麼處理？"]

for q in questions:
    print("問：", q)
    # ① RAG：先找相關條文，整理成一段文字
    hits = st.search_rules(q)
    context = ""
    for rule in hits:
        context = context + "[" + rule["source"] + "] " + rule["title"] + "：" + rule["text"] + "\n"
    # ② 條文放進 system，問題放進 user
    messages = [{"role": "system",
                 "content": "你是工廠的工安小幫手。違規次數一定要用工具查。"
                            "只能根據下面的公安規範回答，最後寫出依據的條文編號。\n" + context},
                {"role": "user", "content": q}]
    # ③ function calling：模型自己查 Log，再回答
    answer = st.ask_with_tools(client, messages)
    print("答：", answer)
    print()
