"""第 12 講共用的三個函式：embed、cosine 來自第 11 講，ask 來自第 05 講。

這支不用單獨執行，step1～step6 會 import 它。需要 .env 的 LLM_*、EMBED_MODEL。
"""
import math
import os
import time

from dotenv import load_dotenv
from openai import OpenAI, RateLimitError

load_dotenv(".env")
client = OpenAI(api_key=os.environ["LLM_API_KEY"],
                base_url=os.environ["LLM_BASE_URL"])
EMBED_MODEL = os.environ["EMBED_MODEL"]


def wait_if_busy(call, **kwargs):
    """照抄就好：呼叫 API；免費額度暫時用完就等 60 秒再試，最多試 5 次。"""
    for _ in range(5):
        try:
            return call(**kwargs)
        except RateLimitError:
            print("  額度暫時用完，等 60 秒……", flush=True)
            time.sleep(60)
    raise SystemExit("等了 5 次還是被擋，請檢查金鑰的額度")


def embed(texts, kind):
    """一批文字 → 一批向量。kind：文件用 passage、問題用 query（只有 NVIDIA 需要）。"""
    extra = {"input_type": kind} if os.environ.get("EMBED_INPUT_TYPE") else {}
    r = wait_if_busy(client.embeddings.create,
                     model=EMBED_MODEL, input=texts, extra_body=extra)
    return [d.embedding for d in r.data]


def cosine(a, b):
    """兩個向量有多像：越大越像。"""
    dot = sum(x * y for x, y in zip(a, b))
    return dot / (math.sqrt(sum(x * x for x in a)) * math.sqrt(sum(y * y for y in b)))


def ask(prompt):
    """把一段文字交給 LLM，拿回它的回答。"""
    r = wait_if_busy(
        client.chat.completions.create,
        model=os.environ["LLM_MODEL"],
        messages=[{"role": "user", "content": prompt}],
        max_completion_tokens=4096)
    return (r.choices[0].message.content or "（空白回覆）").strip()
