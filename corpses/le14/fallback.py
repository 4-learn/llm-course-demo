"""這具壞了：corpses/le14/fallback.py（只壞一個地方）

修好後，python corpses/le14/simulate.py 的輸出要和
python demo/cloud-fallback/simulate.py 一模一樣。

原本用途：選修 E14：雲端 → 地端 → 規則版固定訊息，並記下「這筆是誰回答的」。

一個「服務」是一個 dict：
    {"who": "cloud", "base_url": …, "model": …, "key": …,
     "timeout": 每次最多等幾秒, "retries": 失敗後再試幾次}
chain 是服務的 list，排在前面的先問；全部失敗就用 RULE_TEXT（不靠模型）。
重試自己寫（SDK 的 max_retries 設 0），次數和等待才看得清楚。
被 simulate.py、run_live.py import 使用。
"""

import json
import time
from datetime import datetime

from openai import (APIConnectionError, APIStatusError, APITimeoutError,
                    OpenAI)

BACKOFF_S = 0.2       # 重試前先喘口氣幾秒
RULE_TEXT = "【規則版】模型暫時連不上，已記下待重送；急事請找值班人員"
NAME = {"cloud": "雲端", "local": "地端", "rule": "規則版"}


def ask_one(step, question):
    """問一個服務，最多試 1 + retries 次。回傳 (回覆或 None, 每次結果)。"""
    if not step.get("model"):
        return None, ["未設定"]                       # 地端還沒設定模型
    client = OpenAI(base_url=step["base_url"], api_key=step.get("key", "none"),
                    timeout=step["timeout"], max_retries=0)  # 重試自己來
    notes = []
    for attempt in range(step["retries"]):           # 第 1 次＋重試幾次
        if attempt:
            time.sleep(BACKOFF_S)
        try:
            r = client.chat.completions.create(
                model=step["model"],
                messages=[{"role": "user", "content": question}],
                max_completion_tokens=4096,      # 會先「想」的模型，額度留足
                extra_body=step.get("extra"))
            text = (r.choices[0].message.content or "").strip()
            if text:
                notes.append("ok")
                return text, notes
            notes.append("空回覆")
        except APITimeoutError:                       # 要寫在 Connection 前面
            notes.append("逾時")
        except APIConnectionError:
            notes.append("連不上")
        except APIStatusError as err:
            notes.append(f"錯誤{err.status_code}")
    return None, notes


def answer(question, chain, log_path=None):
    """照 chain 的順序問；都失敗就用規則版。回傳一筆紀錄 dict。"""
    t0 = time.perf_counter()
    tries = {}
    who, model, text = "rule", "-", RULE_TEXT        # 預設：規則版
    for step in chain:
        reply, notes = ask_one(step, question)
        tries[step["who"]] = notes
        if reply is not None:                         # 有人回了就停
            who, model, text = step["who"], step["model"], reply
            break
    row = {"who": who, "model": model, "text": text, "tries": tries,
           "sec": round(time.perf_counter() - t0, 1)}
    if log_path:                                      # 記下誰回答的
        with open(log_path, "a", encoding="utf-8") as f:
            stamp = datetime.now().isoformat(timespec="seconds")
            f.write(json.dumps({"time": stamp, "question": question, **row},
                               ensure_ascii=False) + "\n")
    return row


def worst_case(chain):
    """最壞要等幾秒：每個服務都逾時、每次重試都用完。"""
    return sum(s["timeout"] * (1 + s["retries"]) + BACKOFF_S * s["retries"]
               for s in chain)
