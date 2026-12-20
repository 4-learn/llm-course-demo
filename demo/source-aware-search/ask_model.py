"""把向量找到的段落交給模型回答，再用程式檢查：有沒有附來源標籤、查無時有沒有亂編。

只送合成文字。需要 .env（見 README），在 repo 根目錄執行：
    python demo/source-aware-search/ask_model.py
"""
import os
import sys

from dotenv import load_dotenv
from openai import OpenAI

sys.path.insert(0, os.path.dirname(__file__))  # 讓下一行找得到 kb_search
from kb_search import cite, search  # noqa: E402

load_dotenv(".env")
client = OpenAI(api_key=os.environ["LLM_API_KEY"],
                base_url=os.environ["LLM_BASE_URL"])

for q in ["退貨期限是幾天？", "東西不想要了可以退嗎？", "保固多久？"]:
    best = search(q)  # 向量找最像的文件（永遠會有第 1 名，不代表有答案）
    tag = f"[{best[0]['id']} v{best[0]['ver']}]" if best else None
    context = "\n".join(cite(c) for c in best) or "（沒有找到任何資料）"
    prompt = ("只根據下列資料，用一句繁體中文回答問題。"
              "句尾用 [文件ID v版本] 標出依據，例如 [KB-09 v3]；"
              "資料沒有答案就只回「查無資料」。\n"
              f"資料：\n{context}\n問題：{q}")
    r = client.chat.completions.create(
        model=os.environ["LLM_MODEL"],
        messages=[{"role": "user", "content": prompt}],
        max_completion_tokens=2048,
    )
    reply = (r.choices[0].message.content or "").strip()
    print("問：", q)
    print("  模型：", reply or "（空白回覆）")
    if "查無資料" in reply:  # 找到的段落答不了 → 不能附假標籤
        print("  查無且沒編來源：", "✓" if "[" not in reply else "✗")
    else:
        print("  附上", tag, "：", "✓" if tag in reply else "✗")
