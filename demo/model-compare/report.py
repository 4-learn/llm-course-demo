"""選修 E07：把兩邊的結果放在一起計分，印比較表（離線，不呼叫任何模型）。

讀 out/yolo.json、out/vlm.json（run_yolo.py、run_vlm.py 寫的）；
還沒有就改讀 sample/ 裡的舊資料，並在表上標「模擬」：
    sample/yolo_synthetic.json  合成刮痕圖＋舊 teacher.pt（模擬）
    sample/vlm_stand_in.json    文字模型讀手寫描述（模擬（替身），不是看圖）
規則：兩邊要是同一組圖（image_id 一樣），unknown 也算一張、算錯。
只用標準函式庫。在 repo 根目錄執行：
    python demo/model-compare/report.py
"""

import json
import os
from pathlib import Path

D = Path("demo/model-compare")
OUTDIR = Path(os.environ.get("COMPARE_OUT", D / "out"))   # 和 run_yolo／run_vlm 同一個資料夾


def load(name, sample):
    """先找實測結果，沒有就用 sample，並回傳是不是模擬。"""
    path = OUTDIR / f"{name}.json"
    fake = not path.exists()
    if fake:
        path = D / "sample" / sample
    return json.loads(path.read_text()), fake


def score(records):
    truth = [r["truth"] for r in records]                  # 答案，一張一格
    pred = [r["pred"] for r in records]                    # 預測，一張一格
    pairs = list(zip(truth, pred))
    hit = sum(t == "yes" and p == "yes" for t, p in pairs)    # 抓到的瑕疵
    said_yes = pred.count("yes")                              # 說 yes 幾張
    return {"right": sum(t == p for t, p in pairs),
            "total": len(records),                         # 分母：全部張數
            "unknown": pred.count("unknown"),
            "recall": f"{hit}/{truth.count('yes')}",       # 瑕疵抓到幾張
            "precision": f"{hit}/{said_yes}",              # 說 yes 的對幾張
            "ms": sum(r["ms"] for r in records) / len(records)}


yolo, yolo_fake = load("yolo", "yolo_synthetic.json")
vlm, vlm_fake = load("vlm", "vlm_stand_in.json")
ids_y = [r["image_id"] for r in yolo["records"]]
ids_v = [r["image_id"] for r in vlm["records"]]
if ids_y != ids_v:                                         # 不同組圖就不能比
    raise SystemExit(f"兩邊的圖不一樣：yolo {len(ids_y)} 張、vlm {len(ids_v)} 張")

rows = [("yolo", yolo, yolo_fake), ("vlm", vlm, vlm_fake)]
print("      accuracy  unknown  recall  precision    avg_ms  data")
for name, data, fake in rows:
    s = score(data["records"])
    acc = f"{s['right']}/{s['total']}"                     # 例如 11/16
    tag = "模擬" if fake else "實測"
    print(f"{name:5}{acc:>9}{s['unknown']:>9}{s['recall']:>8}"
          f"{s['precision']:>11}{s['ms']:>10.1f}  {tag}")
for name, data, fake in rows:
    print(f"  {name}：{data['source']}")
if yolo_fake != vlm_fake:                                  # 一邊實測、一邊模擬
    print("注意：兩邊一個實測、一個模擬，只能看格式，不能下結論")
