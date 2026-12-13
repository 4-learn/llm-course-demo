"""同一個告警處置請求，量「第一個字」和「總共」花幾秒，重複幾次取中位數。

用途：比較雲端和地端模型的延遲（選修 E04）。
只送合成的告警文字，不送真實工廠資料。在 repo 根目錄執行：
    python demo/latency-compare/measure.py cloud 5   # 雲端（.env 的 LLM_*）
    python demo/latency-compare/measure.py local 5   # 地端（LOCAL_BASE_URL、LOCAL_MODEL）
    python demo/latency-compare/measure.py cloud 5 nothink   # 請模型不要先「想」
nothink 用 chat_template_kwargs 關掉思考，NVIDIA 免費線的 nemotron 有效；
其他服務不一定支援（Ollama 是否支援待上 Mac 確認）。
地端需要 Ollama 已啟動，模型名稱寫在 .env 的 LOCAL_MODEL（待定：上 Mac 後確認）。
結果存到 demo/latency-compare/results_<cloud|local>[_nothink].json，給 summarize.py 用。
回覆和秒數每次可能不同。
"""

import json
import os
import statistics
import sys
import time
from datetime import date

from dotenv import load_dotenv
from openai import APIConnectionError, APITimeoutError, OpenAI

FOLDER = "demo/latency-compare/"
SYSTEM = ("你是工廠值班助理。告警進來時，只能從白名單選一個第一步："
          "降速運轉、停機並通知值班、通知維修、持續觀察。"
          "只回一行：動作｜理由（20 字內）。")
ALERT = {"line": "A3", "sensor": "馬達溫度", "value": 92, "limit": 80,
         "unit": "°C", "time": "2026-12-13 14:05"}   # 合成的告警


def ask_once(client, model, extra):
    """送一次告警，回傳 (第一個字秒數, 總秒數, 回覆, token 數, 思考 token 數)。"""
    start = time.perf_counter()                       # 按下碼表
    first, text, tokens, think = None, "", None, None
    stream = client.chat.completions.create(
        model=model,
        messages=[{"role": "system", "content": SYSTEM},
                  {"role": "user",
                   "content": json.dumps(ALERT, ensure_ascii=False)}],
        stream=True,                                  # 一段一段送回來
        stream_options={"include_usage": True},       # 最後附上 token 數
        max_completion_tokens=4096,                   # 會先「想」的模型要留足
        extra_body=extra,
    )
    for chunk in stream:
        if chunk.usage:                               # 最後一段：用量
            tokens = chunk.usage.completion_tokens        # 模型吐出幾個 token
            details = chunk.usage.completion_tokens_details
            think = getattr(details, "reasoning_tokens", None)  # 其中「想」的
        if not chunk.choices:
            continue
        piece = chunk.choices[0].delta.content        # 這一段的答案文字
        if piece:
            if first is None:                         # 第一個答案字到了
                first = time.perf_counter() - start
            text += piece
    total = time.perf_counter() - start               # 全部收完
    return first, total, text.strip(), tokens, think


def main():
    load_dotenv(".env")
    target = sys.argv[1] if len(sys.argv) > 1 else "cloud"
    times = int(sys.argv[2]) if len(sys.argv) > 2 else 5
    nothink = len(sys.argv) > 3 and sys.argv[3] == "nothink"
    extra = ({"chat_template_kwargs": {"enable_thinking": False}}
             if nothink else None)
    if target == "local":
        base = os.environ.get("LOCAL_BASE_URL", "http://localhost:11434/v1")
        model = os.environ.get("LOCAL_MODEL", "")
        key = os.environ.get("LOCAL_API_KEY", "ollama")  # Ollama 不檢查
        if not model or "待定" in model:
            sys.exit("LOCAL_MODEL 還沒設定（待定：上 Mac 後確認），沒有實測")
    else:
        base = os.environ["LLM_BASE_URL"]
        model = os.environ["LLM_MODEL"]
        key = os.environ["LLM_API_KEY"]

    client = OpenAI(api_key=key, base_url=base, timeout=60, max_retries=0)
    tag = target + ("_nothink" if nothink else "")
    print(f"{tag}｜{model}｜同一則告警送 {times} 次")
    runs = []
    for i in range(1, times + 1):
        try:
            first, total, reply, tokens, think = ask_once(client, model, extra)
        except (APIConnectionError, APITimeoutError):
            sys.exit(f"連不到 {target} 模型（{base}），沒有實測")
        runs.append({"first": first, "total": total, "reply": reply,
                     "tokens": tokens, "think": think})
        shown = f"{first:5.2f}" if first is not None else "  ---"
        print(f"第 {i} 次  第一個字 {shown} s  總共 {total:5.2f} s"
              f"  {tokens} tokens（想 {think}）  {reply[:20]}")

    firsts = [r["first"] for r in runs if r["first"] is not None]
    if firsts:
        print(f"中位數  第一個字 {statistics.median(firsts):5.2f} s"
              f"  總共 {statistics.median(r['total'] for r in runs):5.2f} s")
    out = {"target": tag, "model": model, "date": str(date.today()),
           "runs": runs}
    with open(FOLDER + f"results_{tag}.json", "w", encoding="utf-8") as f:
        json.dump(out, f, ensure_ascii=False, indent=1)
    print(f"已存 {FOLDER}results_{tag}.json")


if __name__ == "__main__":
    main()
