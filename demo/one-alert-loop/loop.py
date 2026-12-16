"""選修 E19 綜合 workshop：一張圖走完一輪——YOLO → VLM 確認 → 地端初期應變 → 白名單確認 → 雲端週報。

每一段都能用環境變數切換「真服務」或「模擬」，沒設就是模擬（離線、每次輸出一樣）：
    LIVE_YOLO=1   ① 呼叫影像課的偵測服務 DETECT_URL（E11 的 detect_service.py，POST 圖片）
    LIVE_VLM=1    ② 呼叫地端看圖模型（LOCAL_BASE_URL、LOCAL_VLM_MODEL，E05）
    LIVE_LOCAL=1  ③ 呼叫地端文字模型（LOCAL_BASE_URL、LOCAL_MODEL，E03）
    CONFIRM=ask   ④ 真的問值班人員（鍵盤輸入 y/n）；CONFIRM=no 模擬按「拒絕」
    LIVE_CLOUD=1  ⑤ 呼叫雲端模型寫週報建議（.env 的 LLM_*，E13）
模擬時可換替身的回答（練習「先猜」用）：
    SIM_VLM=yes|no|unknown|fence   ② 替身 VLM 回什麼（fence＝多包一層 ```）
    SIM_ACTION=recheck_image|…     ③ 替身地端模型挑哪個動作（可故意填白名單外的）
模擬的那一段，輸出會標【模擬】；真的那一段標【真】。模擬的分數與回覆是寫死在下面的範例，
不是模型跑出來的。真服務連不到時照現場規則處理（VLM 當 unknown、地端退回保底），
並且明白印出「連不到」，不會假造回覆。回覆每次可能不同。
程式只「模擬執行」動作（印出來），不接任何產線設備。
在 repo 根目錄執行（圖：good/003、scratch/008、scratch/015，或自己的圖檔路徑）：
    python demo/one-alert-loop/loop.py
    python demo/one-alert-loop/loop.py scratch/015
    LIVE_CLOUD=1 python demo/one-alert-loop/loop.py
"""

import base64
import csv
import json
import os
import sys
import urllib.request
from collections import Counter
from pathlib import Path

sys.dont_write_bytecode = True                # 不在別講的資料夾留下 __pycache__
sys.path.insert(0, "demo/alert-first-step")   # E03 的程式關卡
sys.path.insert(0, "demo/weekly-report")      # E13 的數字檢查
from rules import ALLOWED, check_alert, check_reply, fallback  # noqa: E402
from check_numbers import check, numbers_in  # noqa: E402

TEST = Path("demo/defect-inspection/fake_mvtec/bottle/test")   # 合成圖
LOW, HIGH = 0.39, 0.68          # E08 選出的兩條線（級聯，E10）
CAMERA, LINE = "cam-1", "B"     # 這台相機裝在 B 線
TIME = "2026-12-13T21:30:00"    # 模擬的拍照時間（週報那週的最後一天）

# ── 模擬用的範例（寫死的，不是模型跑出來的）────────────────
SIM_YOLO = {"good/003": ("scratch", 0.12),     # 很像良品
            "scratch/008": ("scratch", 0.55),  # 沒把握：中間那段
            "scratch/015": ("scratch", 0.83)}  # 很像瑕疵
SIM_VLM = {"yes": '{"defect": "yes", "confidence": 80, "evidence": "中段有細亮線"}',
           "no": '{"defect": "no", "confidence": 70, "evidence": "表面平整"}',
           "unknown": '{"defect": "unknown", "confidence": 20, "evidence": "反光"}',
           "fence": '```json\n{"defect": "yes"}\n```'}   # 多包一層 ```
VLM_PROMPT = ("你是產品外觀檢查員。看這張圖判斷有沒有刮痕。\n"
              "只回一行 JSON，不要加 ``` 或任何其他文字：\n"
              '{"defect": "yes 或 no 或 unknown", '
              '"confidence": 0 到 100 的整數, "evidence": "圖上的根據"}\n'
              "看不清楚就填 unknown。")
LOCAL_PROMPT = ("你是工廠產線的值班助理。收到一筆瑕疵告警 JSON，"
                "寫一句給現場人員看的中文通知（60 字內，要寫出相機編號），"
                "並從下列動作挑一個當第一步建議：\n"
                + "\n".join(f"- {k}：{v}" for k, v in ALLOWED.items())
                + '\n只回一行 JSON，不要加 ```：\n{"message": "…", "action": "…"}')
WEEK_RULE = ("你是工廠的品質工程師。寫 3 條下週的改善建議，每條一行、30 字內，"
             "用繁體中文。每條都要引用一個數字當根據。只能使用統計表裡出現的數字，"
             "不要自己計算百分比或平均。不要加標題、不要加前言。")


def live(name):
    return os.environ.get(name, "0") == "1"   # 只有 "1" 算開；"0" 也是字串


def tag(on):
    return "【真】" if on else "【模擬】"


def local_client(model_key):
    """地端（Ollama）的 OpenAI 相容端點；模型名沒設就停。"""
    from dotenv import load_dotenv
    from openai import OpenAI
    load_dotenv(".env")
    model = os.environ.get(model_key, "")
    if not model or "待定" in model:
        sys.exit(f"{model_key} 還沒設定（待定：上 Mac 後確認），不能實測")
    base = os.environ.get("LOCAL_BASE_URL", "http://localhost:11434/v1")
    key = os.environ.get("LOCAL_API_KEY", "ollama")   # Ollama 不檢查 key
    return OpenAI(base_url=base, api_key=key, timeout=180, max_retries=0), model


def ask(client, model, messages):
    """問模型；連不到回 None（由呼叫的人決定保底）。"""
    from openai import APIConnectionError
    try:
        r = client.chat.completions.create(model=model, messages=messages,
                                           max_completion_tokens=4096)
    except APIConnectionError:
        return None
    return (r.choices[0].message.content or "").strip()


# ① YOLO：看圖給分數（影像課的模型）
def step_yolo(path, name):
    if not live("LIVE_YOLO"):
        if name not in SIM_YOLO:
            sys.exit(f"模擬模式只有 {list(SIM_YOLO)} 的分數；別的圖請開 LIVE_YOLO=1")
        return SIM_YOLO[name]
    url = os.environ.get("DETECT_URL", "")
    if not url:
        sys.exit("LIVE_YOLO=1 但沒設 DETECT_URL（影像課偵測服務的網址）")
    req = urllib.request.Request(url, data=path.read_bytes(),
                                 headers={"Content-Type": "image/jpeg"})
    try:
        with urllib.request.urlopen(req, timeout=30) as resp:
            found = json.loads(resp.read())     # {"conf", "kind", ...}
    except OSError as err:
        sys.exit(f"連不到偵測服務（{url}）：{err}；這一輪停在 ①")
    return found["kind"] or "unknown", float(found["conf"])


def check_vlm(text):
    """VLM 回覆 → yes／no／unknown；不合格式一律 unknown（不猜）。"""
    try:
        row = json.loads(text)
    except json.JSONDecodeError:
        return "unknown", "不是 JSON"
    if not isinstance(row, dict) or row.get("defect") not in ("yes", "no", "unknown"):
        return "unknown", "欄位不對"
    return row["defect"], "合法"


# ② VLM：沒把握的那一段，再請看圖模型確認
def step_vlm(path):
    if not live("LIVE_VLM"):
        return SIM_VLM[os.environ.get("SIM_VLM", "yes")]   # 換替身的回答
    client, model = local_client("LOCAL_VLM_MODEL")
    url = "data:image/png;base64," + base64.b64encode(path.read_bytes()).decode()
    content = [{"type": "text", "text": VLM_PROMPT},
               {"type": "image_url", "image_url": {"url": url}}]
    return ask(client, model, [{"role": "user", "content": content}])


# ③ 地端文字模型：寫通知＋從白名單挑第一步
def step_local(alert):
    if not live("LIVE_LOCAL"):                # 替身：動作可用 SIM_ACTION 換
        action = os.environ.get("SIM_ACTION", "recheck_image")
        return json.dumps({"message": f"{alert['camera']} 疑似{alert['kind']}，"
                           "請重拍複檢", "action": action}, ensure_ascii=False)
    client, model = local_client("LOCAL_MODEL")
    return ask(client, model, [
        {"role": "system", "content": LOCAL_PROMPT},
        {"role": "user", "content": json.dumps(alert, ensure_ascii=False)}])


# ④ 白名單＋人員確認（E17）：模型只提議，人按確認才執行
def step_confirm(action):
    if action not in ALLOWED:                 # 再擋一次：不在白名單不排隊
        return "BLOCK", f"{action!r} 不在白名單，不排隊"
    pid = "a00001"                            # 待確認佇列的編號
    print(f"④ 白名單 {action} → PENDING {pid}（等人確認）")
    mode = os.environ.get("CONFIRM", "yes")
    if mode == "ask":
        answer = input(f"   {pid} {action}（{ALLOWED[action]}）確認嗎？[y/n] ")
        ok, who = answer.strip().lower() == "y", "【真】"
    else:
        ok, who = mode == "yes", "【模擬】"
    if not ok:
        return pid, f"值班人員{who}按拒絕 → 不執行，記一筆"
    return pid, f"值班人員{who}按確認 → 執行 {action}（模擬，沒接產線）"


# ⑤ 雲端週報：這一筆加進本週紀錄，程式算數字，雲端只寫建議（E13）
def week_stats(alert):
    with open("demo/weekly-report/alerts_week.csv", encoding="utf-8") as f:
        rows = list(csv.DictReader(f))        # 本週 129 筆（合成，模擬）
    rows.append({"time": alert["time"].replace("T", " ")[:16], "line": LINE,
                 "kind": alert["kind"], "conf": str(alert["conf"])})
    kinds = Counter(r["kind"] for r in rows)
    return {"期間": "2026-12-07 ~ 2026-12-13", "總件數": len(rows),
            "類型": dict(kinds.most_common()),
            "產線": dict(sorted(Counter(r["line"] for r in rows).items())),
            "最多的類型": kinds.most_common(1)[0][0]}


def step_cloud(stats):
    if not live("LIVE_CLOUD"):
        top = stats["最多的類型"]             # 程式模板（模擬，不是模型寫的）
        return (f"1. {top} 本週 {stats['類型'][top]} 件最多，先查換模與治具\n"
                f"2. B 線 {stats['產線']['B']} 件多於 A 線，先排 B 線點檢\n"
                f"3. 本週共 {stats['總件數']} 件，下週同樣統計再比較")
    from dotenv import load_dotenv
    from openai import APIConnectionError, OpenAI
    load_dotenv(".env")
    client = OpenAI(api_key=os.environ["LLM_API_KEY"],
                    base_url=os.environ["LLM_BASE_URL"], timeout=120)
    try:
        r = client.chat.completions.create(
            model=os.environ["LLM_MODEL"], max_completion_tokens=16384,
            messages=[{"role": "system", "content": WEEK_RULE},
                      {"role": "user", "content": "一週告警統計：\n"
                       + json.dumps(stats, ensure_ascii=False)}])
    except APIConnectionError:
        sys.exit("連不到雲端模型（週報下週再跑也可以）；這一輪停在 ⑤")
    return (r.choices[0].message.content or "").strip()


def main():
    name = sys.argv[1] if len(sys.argv) > 1 else "scratch/008"
    path = Path(name) if Path(name).is_file() else TEST / f"{name}.png"
    print(f"== 一張圖走完一輪｜{path.name}｜{CAMERA}（{LINE} 線）")

    kind, conf = step_yolo(path, name)                       # ①
    print(f"① YOLO  {tag(live('LIVE_YOLO'))} {kind} conf={conf:.2f}", end=" ")
    if conf < LOW:
        print(f"< {LOW} → 很像良品，不發告警。這一輪結束")
        return
    if conf >= HIGH:
        print(f">= {HIGH} → 有把握，不問 VLM")
        vlm = "skip"
    else:
        print(f"介於 {LOW}～{HIGH} → 沒把握，問 VLM")
        reply = step_vlm(path)                               # ②
        if reply is None:
            print("② VLM   【真】連不到地端看圖模型，請確認 Ollama 已啟動")
            vlm, why = "unknown", "沒有回覆（不是模型回的）"
        else:
            vlm, why = check_vlm(reply)
            print(f"② VLM   {tag(live('LIVE_VLM'))} 回覆 {reply.replace(chr(10), ' ')}")
        print(f"   → {why}，defect={vlm}", end=" ")
        if vlm == "no":
            print("→ VLM 說沒有，不發告警，記一筆給人抽查")
            return
        print("→ 發告警" + ("（看不清楚，請人確認）" if vlm == "unknown" else ""))

    alert = {"alert_id": "L001", "camera": CAMERA, "source": "cascade",
             "kind": kind, "conf": conf, "vlm": vlm, "count": 1, "time": TIME}
    print(f"   告警 L001：{CAMERA} {kind} conf={conf:.2f} vlm={vlm}")

    bad = check_alert(alert)                                 # ③
    reply = None if bad else step_local(alert)
    if reply is None and not bad:
        print("③ 地端  【真】連不到地端模型，請確認 Ollama 已啟動")
    if reply is None:
        why = bad or "沒有回覆，退回保底（不是模型回的）"
        final = fallback(alert, why)
    else:
        print(f"③ 地端  {tag(live('LIVE_LOCAL'))} 回覆 {reply}")
        ok, why = check_reply(reply, alert)
        final = ok or fallback(alert, why)
    print(f"   → {why or '合格'}：建議 {final['action']}"
          f"（{ALLOWED[final['action']]}）")
    print(f"   通知：{final['message']}")

    pid, result = step_confirm(final["action"])              # ④
    if pid == "BLOCK":
        print(f"④ 白名單 {result}")
    else:
        print(f"   {result}")

    stats = week_stats(alert)                                # ⑤
    text = step_cloud(stats)
    print(f"⑤ 雲端  {tag(live('LIVE_CLOUD'))} 本週 {stats['總件數']} 件"
          f"（含這一筆），{stats['最多的類型']} 最多")
    for line in text.splitlines():
        print("   " + line)
    wrong = check(text, stats)
    print(f"   數字檢查：{len(numbers_in(text))} 個數字，"
          + ("都查得到 ✓" if not wrong else f"{len(wrong)} 個查不到 ✗ 退回"))

    marks = {"YOLO": "LIVE_YOLO", "VLM": "LIVE_VLM", "地端": "LIVE_LOCAL",
             "雲端": "LIVE_CLOUD"}
    used = " ".join(f"{k}={'真' if live(v) else '模擬'}" for k, v in marks.items())
    who = "真" if os.environ.get("CONFIRM") == "ask" else "模擬"
    print(f"-- 這一輪：{used} 確認={who}")


if __name__ == "__main__":
    main()
