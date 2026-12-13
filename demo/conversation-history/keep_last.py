"""對話記憶：同一個問題，只帶最後 n 則歷史，模型答得出來嗎？

需要 .env（免費線、付費線皆可），在 repo 根目錄執行：
    python demo/conversation-history/keep_last.py
回覆每次可能不同；只送合成的對話。
"""

import os

from dotenv import load_dotenv
from openai import OpenAI

load_dotenv()  # 讀 .env：網址、金鑰、模型 ID
client = OpenAI(api_key=os.environ["LLM_API_KEY"],
                base_url=os.environ["LLM_BASE_URL"])

history = [  # 程式自己保存的對話紀錄
    {"role": "user", "content": "我喜歡烏龍茶。"},
    {"role": "assistant", "content": "好的，記住了。"},
    {"role": "user", "content": "我剛才說喜歡什麼？只回飲料名稱。"},
]
for n in [3, 2, 1]:  # 分別帶最後 3、2、1 則
    sent = history[-n:]  # 切片：只拿最後 n 則送出
    response = client.chat.completions.create(
        model=os.environ["LLM_MODEL"],
        messages=sent,
        max_completion_tokens=4096,  # 留空間給推理
    )
    reply = (response.choices[0].message.content or "").strip()
    used = response.usage.prompt_tokens  # 這次送進去幾個 token
    print(f"帶 {n} 則（輸入 {used} token）→ {reply[:30]!r}")
