"""第 13 講：用 Python 呼叫本機的 Ollama（OpenAI SDK）。

和第 05 講呼叫雲端模型的寫法一模一樣，只換了 base_url：
    雲端：https://integrate.api.nvidia.com/v1（資料送出這台電腦）
    本機：http://127.0.0.1:11434/v1（loopback，資料不出去）
要先開著 Ollama，並已下載 qwen3:4b-instruct。在同一台電腦執行：
    python demo/local-endpoint-check/ollama_chat.py
"""
from openai import OpenAI

client = OpenAI(base_url="http://127.0.0.1:11434/v1",   # 本機的 Ollama
                api_key="ollama")                       # 本機不檢查金鑰，隨便填
r = client.chat.completions.create(
    model="qwen3:4b-instruct",
    messages=[{"role": "user", "content": "請只回一句：我喜歡彈鋼琴。"}],
)
print(r.choices[0].message.content)
