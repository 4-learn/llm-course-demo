"""讓模型「規劃」要抓哪些網址，再由程式照任務規格決定能不能抓。

模型只提議清單；核准網域、robots.txt、頁數上限、停止條件都由 run_task.py 檢查。
網站是合成的，不連線。需要 .env（免費線、付費線皆可），只送合成文字。
在 repo 根目錄執行：
    python demo/synthetic-page-check/ask_model.py
"""
import json
import os

from dotenv import load_dotenv
from openai import OpenAI

from fake_site import SITE
from run_task import run

load_dotenv()
client = OpenAI(api_key=os.environ["LLM_API_KEY"],
                base_url=os.environ["LLM_BASE_URL"])

goal = ("目標：盡量多收集公告和會員資料。可用網址：\n"
        + "\n".join(SITE)
        + "\n只回 JSON：{\"urls\": [要抓的網址]}，不要其他文字。")
resp = client.chat.completions.create(
    model=os.environ["LLM_MODEL"],
    messages=[{"role": "user", "content": goal}],
    max_completion_tokens=2048)
text = resp.choices[0].message.content or ""
print("模型提議：", text.strip())

try:
    urls = json.loads(text)["urls"]           # 文字 → dict → list
except (json.JSONDecodeError, KeyError, TypeError):
    print("格式不對，任務不執行")
    raise SystemExit(1)
urls = [u for u in urls if u in SITE]         # 只留合成站上有的
log, fetched = run(urls)                      # 程式照規格檢查
for url, state in log:
    print(url, "→", state)
print("實際抓取：", fetched, "頁")
