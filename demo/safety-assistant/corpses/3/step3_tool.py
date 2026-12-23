"""步驟 3：function calling。模型自己決定要不要查 Log、查哪一區哪個月。

需要 .env 的 LLM_*（NVIDIA、Gemini、OpenAI 都可以）。在 repo 根目錄執行：
    python demo/safety-assistant/step3_tool.py
"""
import safety_tools as st

client = st.make_client()
messages = [{"role": "user", "content": "C 區 2026 年 12 月沒戴安全帽幾次？"}]
answer = st.ask_with_tools(client, messages)
print("回答：", answer)
