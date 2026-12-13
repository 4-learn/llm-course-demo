"""選修 E02：同一組 12 題告警分類，考一個模型：答對幾題、每秒幾個 token、佔多少記憶體。

題目在 questions.jsonl（合成告警文字，每題標好「緊急／一般／誤報」），
做法沿用第 15 講〈評估驅動開發：固定案例〉：題目和答案先寫好，換模型時不動。
在 repo 根目錄執行：
    python demo/model-pick/compare.py local            # 地端：.env 的 LOCAL_MODEL
    python demo/model-pick/compare.py local <模型名>    # 地端：換另一個模型（第二個候選）
    python demo/model-pick/compare.py cloud            # 雲端對照：.env 的 LLM_*
地端需要 Ollama 已啟動（LOCAL_BASE_URL，預設 http://localhost:11434/v1），
模型名稱待定：上 Mac 後確認。連不到就停下並說明，不會假造回覆。
結果存成 demo/model-pick/results_<模型名>.json，給 pick.py 挑模型用。
回覆和秒數每次可能不同。
"""

import json
import os
import sys
import time
import urllib.request
from datetime import date
from pathlib import Path

from dotenv import load_dotenv
from openai import APIConnectionError, APITimeoutError, OpenAI

HERE = Path(__file__).parent
LABELS = ["緊急", "一般", "誤報"]
SYSTEM = ("你是工廠產線的值班助理。把一則告警分成一類：\n"
          "緊急＝有人或設備有危險、或大量瑕疵，要馬上處理\n"
          "一般＝真的瑕疵但不急，排進待辦\n"
          "誤報＝鏡頭、光線、測試造成的假告警\n"
          "只回類別名稱兩個字，不要解釋。")


def parse_label(reply):
    """從回覆找出類別；剛好找到一個才算，否則回 None。"""
    found = [x for x in LABELS if x in reply]
    return found[0] if len(found) == 1 else None


def ollama_memory_gb(base_url, model):
    """問 Ollama 的 /api/ps：這個模型現在佔多少記憶體（GB）。讀不到回 None。"""
    root = base_url.removesuffix("/").removesuffix("/v1")
    try:
        with urllib.request.urlopen(root + "/api/ps", timeout=5) as r:
            running = json.load(r).get("models", [])
    except OSError:
        return None
    for m in running:
        if m.get("name") == model or m.get("model") == model:
            return round(m.get("size", 0) / 1024**3, 1)
    return None


def main():
    load_dotenv(".env")
    target = sys.argv[1] if len(sys.argv) > 1 else "local"
    if target == "local":
        base = os.environ.get("LOCAL_BASE_URL", "http://localhost:11434/v1")
        model = sys.argv[2] if len(sys.argv) > 2 else os.environ.get("LOCAL_MODEL", "")
        key = os.environ.get("LOCAL_API_KEY", "ollama")   # Ollama 不檢查
        if not model or "待定" in model:
            sys.exit("LOCAL_MODEL 還沒設定（待定：上 Mac 後確認），沒有實測")
    elif target == "cloud":
        base = os.environ["LLM_BASE_URL"]
        model = os.environ["LLM_MODEL"]
        key = os.environ["LLM_API_KEY"]
    else:
        sys.exit("用法：compare.py local [模型名] 或 compare.py cloud")

    cases = [json.loads(line) for line in
             (HERE / "questions.jsonl").read_text(encoding="utf-8").splitlines()]
    client = OpenAI(api_key=key, base_url=base, timeout=300)

    def ask(text):
        start = time.perf_counter()
        r = client.chat.completions.create(
            model=model,
            messages=[{"role": "system", "content": SYSTEM},
                      {"role": "user", "content": text}],
            max_completion_tokens=4096,  # 會先「想」的模型，額度要留足
        )
        seconds = time.perf_counter() - start
        reply = (r.choices[0].message.content or "").strip()
        details = r.usage.completion_tokens_details        # 其中「先想」的
        think = getattr(details, "reasoning_tokens", None) or 0
        return reply, r.usage.completion_tokens, think, seconds

    try:
        ask("暖身：cam-0 測試訊息")   # 第一次要把模型載入記憶體，不計分
    except (APIConnectionError, APITimeoutError):
        sys.exit(f"連不到 {target} 模型（{base}），請確認 Ollama 已啟動；沒有實測")

    rows, right, urgent_right = [], 0, 0
    for c in cases:
        reply, tokens, think, seconds = ask(c["alert"])
        got = parse_label(reply)
        ok = got == c["label"]
        right += ok
        urgent_right += ok and c["label"] == "緊急"
        rows.append({"id": c["id"], "label": c["label"], "got": got,
                     "reply": reply, "tokens": tokens, "think": think,
                     "seconds": round(seconds, 2)})
        print(f"{'✓' if ok else '✗'} {c['id']} 應為{c['label']} "
              f"→ {got or '無法判讀'}｜{tokens} tokens {seconds:.1f} 秒")

    total_tokens = sum(r["tokens"] for r in rows)
    total_seconds = sum(r["seconds"] for r in rows)
    speed = round(total_tokens / total_seconds, 1)        # 每秒幾個 token
    per_q = round(total_seconds / len(rows), 1)            # 每題平均幾秒
    memory = ollama_memory_gb(base, model) if target == "local" else None
    urgent_n = sum(c["label"] == "緊急" for c in cases)
    print(f"\n{target}｜{model}")
    print(f"答對 {right}/{len(cases)}（緊急 {urgent_right}/{urgent_n}）"
          f"｜{speed} tokens/s｜每題 {per_q} 秒｜記憶體 "
          + (f"{memory} GB" if memory is not None else "讀不到（雲端看不到）"))

    out = {"target": target, "model": model, "date": str(date.today()),
           "right": right, "total": len(cases), "urgent_right": urgent_right,
           "urgent_total": urgent_n, "tokens_per_s": speed, "sec_per_q": per_q,
           "memory_gb": memory, "rows": rows}
    name = model.replace("/", "_").replace(":", "_")
    path = HERE / f"results_{name}.json"
    path.write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"存到 {os.path.relpath(path)}")


if __name__ == "__main__":
    main()
