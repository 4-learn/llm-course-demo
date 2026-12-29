"""這具壞了：corpses/l08/chat.py

飲料店的聊天機器人會失憶：客人剛說過的話，下一句就忘了。
壞了兩個地方，都和「誰負責記住對話」有關。

需要 .env、要連網。在 repo 根目錄執行：
    python corpses/l08/chat.py
"""

import os

from dotenv import load_dotenv
from openai import OpenAI, RateLimitError

load_dotenv()  # 讀 .env：網址、金鑰、模型 ID
client = OpenAI(api_key=os.environ["LLM_API_KEY"],
                base_url=os.environ["LLM_BASE_URL"])

SYSTEM = {"role": "system", "content": "你是飲料店店員，只用繁體中文、一句話回答。"}
SAYS = ["我喜歡烏龍茶。", "我對牛奶過敏。", "我剛才說喜歡什麼？對什麼過敏？"]  # 客人依序說三句

counts = []  # 每一輪送出幾則，最後檢查用
for text in SAYS:
    messages = [SYSTEM]
    messages.append({"role": "user", "content": text})

    sent = messages                # 這一輪要送出去的對話
    counts.append(len(sent))
    print("客人：", text)
    print("  送出", len(sent), "則：", [m["role"] for m in sent])
    try:
        response = client.chat.completions.create(
            model=os.environ["LLM_MODEL"],
            messages=sent,
            max_completion_tokens=4096,  # 留空間給推理
        )
    except RateLimitError:
        raise SystemExit("問太快了（HTTP 429），等一分鐘再跑一次")
    reply = (response.choices[0].message.content or "").strip()
    print("店員：", reply)

# 記得住的話，每一輪會多兩則：客人一句、店員一句
print("✓" if counts == [2, 4, 6] else "✗", "三輪送出的則數：", counts, "（應該是 [2, 4, 6]）")
