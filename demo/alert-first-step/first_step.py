"""選修 E03：告警進來 → 模型寫通知＋建議第一步 → 程式檢查 → 不合格退回保底。

告警是 alerts.jsonl 的 6 筆合成資料（模擬 YOLO／級聯送來的 JSON），不送影像或個資。
模型只「建議」，程式不執行任何動作（執行與人員確認是 E17 的事）。
在 repo 根目錄執行：
    python demo/alert-first-step/first_step.py local   # 地端（LOCAL_BASE_URL、LOCAL_MODEL）
    python demo/alert-first-step/first_step.py cloud   # 雲端對照（.env 的 LLM_*）
地端需要 Ollama 已啟動，模型名稱寫在 .env 的 LOCAL_MODEL（待定：上 Mac 後確認）。
連不到就停下並說明，不會假造回覆。回覆每次可能不同。
"""

import json
import os
import sys
import time
from pathlib import Path

from dotenv import load_dotenv
from openai import APIConnectionError, OpenAI

HERE = Path(__file__).parent
sys.path.insert(0, str(HERE))
from rules import ALLOWED, check_alert, check_reply, fallback  # noqa: E402

SYSTEM = ("你是工廠產線的值班助理。收到一筆瑕疵告警 JSON，"
          "寫一句給現場人員看的中文通知（60 字內，要寫出相機編號），"
          "並從下列動作挑一個當第一步建議：\n"
          + "\n".join(f"- {k}：{v}" for k, v in ALLOWED.items())
          + "\n只回一行 JSON，不要加 ```：\n"
          '{"message": "…", "action": "…"}')

load_dotenv(".env")
target = sys.argv[1] if len(sys.argv) > 1 else "local"
if target == "local":
    base = os.environ.get("LOCAL_BASE_URL", "http://localhost:11434/v1")
    model = os.environ.get("LOCAL_MODEL", "")
    key = os.environ.get("LOCAL_API_KEY", "ollama")  # Ollama 不檢查 key
    if not model or "待定" in model:
        sys.exit("LOCAL_MODEL 還沒設定（待定：上 Mac 後確認），沒有實測")
else:
    base = os.environ["LLM_BASE_URL"]
    model = os.environ["LLM_MODEL"]
    key = os.environ["LLM_API_KEY"]
client = OpenAI(api_key=key, base_url=base, timeout=120)

passed = 0
print(f"== {target}｜{model}")
for line in (HERE / "alerts.jsonl").read_text(encoding="utf-8").splitlines():
    alert = json.loads(line)
    bad = check_alert(alert)                  # 告警本身就壞了 → 不問模型
    if bad:
        final = fallback(alert, bad)
        print(f"↩ {alert['alert_id']} {final['action']:13} {bad}（沒問模型）")
        continue
    start = time.perf_counter()
    try:
        r = client.chat.completions.create(
            model=model,
            messages=[{"role": "system", "content": SYSTEM},
                      {"role": "user", "content": line}],
            max_completion_tokens=4096)       # 會先「想」的模型，額度要留足
    except APIConnectionError:
        sys.exit(f"連不到 {target} 模型（{base}），請確認 Ollama 已啟動；沒有實測")
    sec = time.perf_counter() - start
    text = (r.choices[0].message.content or "").strip()
    ok, why = check_reply(text, alert)        # 程式檢查
    final = ok or fallback(alert, why)        # 不合格 → 保底
    passed += ok is not None
    mark = "✓" if ok else "↩"
    print(f"{mark} {alert['alert_id']} {final['action']:13} "
          f"{why or '合格'}（{sec:.1f} 秒）")
    print(f"     通知：{final['message']}")
print(f"模型回覆合格 {passed} 筆；其餘都退回 notify_oncall；程式沒有執行任何動作")
