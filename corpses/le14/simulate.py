"""這具壞了：corpses/le14/simulate.py（壞在旁邊的 fallback.py，這支沒壞）

修好後輸出要和 python demo/cloud-fallback/simulate.py 一模一樣。

原本用途：選修 E14：用本機假服務跑 5 種狀況，看 fallback 有沒有照順序、記錄對不對。

【模擬】雲端、地端都是 fake_services.py 開的假服務（只回固定的字，不是模型）；
秒數是「等逾時」的時間，不是模型的速度。全部離線，不需要 .env、不連網。
真的地端接手要上老師 Mac 跑 run_live.py（【待實測】）。
在 repo 根目錄執行（約 12 秒）：
    python corpses/le14/simulate.py
"""

import sys
import time
from collections import Counter
from pathlib import Path

HERE = Path(__file__).parent
sys.path.insert(0, "demo/cloud-fallback")   # 假服務用 demo 的
sys.path.insert(0, str(HERE))               # fallback 用這具的
from fake_services import start  # noqa: E402
from fallback import NAME, answer, worst_case  # noqa: E402
from openai import APITimeoutError, OpenAI  # noqa: E402

QUESTION = "彙整本週告警：1 號線 5 次、2 號線 12 次、3 號線 25 次，哪條線最該先處理？"
LOG = HERE / "answers_sim.jsonl"
CASES = [  # (狀況, 假雲端模式, 假地端模式)
    ("S1 雲端正常", "ok", "ok"),
    ("S2 雲端逾時", "slow", "ok"),
    ("S3 雲端逾時＋地端斷", "slow", "down"),
    ("S4 雲端忙一次", "flaky", "ok"),
    ("S5 全部斷線", "down", "down"),
]


def make_chain(cloud_mode, local_mode):
    """雲端 → 地端；秒數和次數只改這裡。"""
    return [
        {"who": "cloud", "model": "fake-cloud", "timeout": 1.0, "retries": 1,
         "base_url": start(cloud_mode, "（假雲端固定回覆）")},
        {"who": "local", "model": "fake-local", "timeout": 1.0, "retries": 0,
         "base_url": start(local_mode, "（假地端固定回覆）")},
    ]


LOG.unlink(missing_ok=True)                    # 每次重跑都從空的開始
print("【模擬】假服務，不是模型；秒數是等逾時的時間，四捨五入")
print(f"最壞要等 {worst_case(make_chain('down', 'down')):.1f} 秒才輪到規則版")
rows = []
for label, cloud_mode, local_mode in CASES:
    row = answer(QUESTION, make_chain(cloud_mode, local_mode), LOG)
    rows.append(row)
    tried = "｜".join(f"{NAME[k]}: {','.join(v)}" for k, v in row["tries"].items())
    print(f"{label}｜回答：{NAME[row['who']]}｜約 {row['sec']:.0f} 秒")
    print(f"   試過 {tried}")
count = Counter(r["who"] for r in rows)
print("誰回答的：", "、".join(f"{NAME[k]} {count[k]}" for k in NAME))
ok = all(r["text"] for r in rows)
print("✓ 5 筆都有回覆，紀錄在 answers_sim.jsonl" if ok else "✗ 有一筆沒有回覆")

# 對照：OpenAI() 沒寫 max_retries（SDK 預設會偷偷重試）
sdk = OpenAI(base_url=start("slow"), api_key="none", timeout=1.0)
t0 = time.perf_counter()
try:
    sdk.chat.completions.create(model="fake", messages=[
        {"role": "user", "content": QUESTION}])
except APITimeoutError:
    print(f"對照 SDK 預設 max_retries={sdk.max_retries}："
          f"約 {time.perf_counter() - t0:.0f} 秒才放棄")
