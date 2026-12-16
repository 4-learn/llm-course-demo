"""選修 E09：自報信心度 vs. 實際正確率，分箱做成「可靠度表」（只用標準函式庫）。

讀一份紀錄（每筆至少有 confidence 0～100、correct True/False）：
  預設：sim_records.json（make_sim_records.py 產生的「模擬」紀錄）
  上 Mac 後：vlm_records.json（ask_vlm_confidence.py 的真 VLM 紀錄）
1. 答錯、答對兩組，各算自報信心度平均
2. 每 10 分一箱，算每箱的題數、平均自報、實際正確率、落差
在 repo 根目錄執行：
    python demo/vlm-confidence/calibration_bins.py
    python demo/vlm-confidence/calibration_bins.py demo/vlm-confidence/vlm_records.json
"""

import json
import sys


def load(path):
    """讀紀錄；confidence 是 None（格式壞掉）的不計分。"""
    with open(path, encoding="utf-8") as f:
        return [r for r in json.load(f) if r["confidence"] is not None]


def bin_table(records):
    """分箱：95 → 90、72 → 70；100 併進 90 那箱。回傳每箱一列。"""
    bins = {}
    for r in records:
        b = min(r["confidence"] // 10 * 10, 90)
        bins.setdefault(b, []).append(r)        # 沒有這箱就先開一個
    rows = []
    for b in sorted(bins):                      # 由低到高
        group = bins[b]
        avg = sum(r["confidence"] for r in group) / len(group)
        acc = sum(r["correct"] for r in group) / len(group) * 100
        rows.append((b, len(group), avg, acc))
    return rows


if __name__ == "__main__":
    path = (sys.argv[1] if len(sys.argv) > 1
            else "demo/vlm-confidence/sim_records.json")
    records = load(path)
    print(f"讀 {path}：{len(records)} 筆")

    wrong = [r for r in records if not r["correct"]]
    right = [r for r in records if r["correct"]]
    for name, group in [("答錯", wrong), ("答對", right)]:
        if group:                               # 空的組不能除
            avg = sum(r["confidence"] for r in group) / len(group)
            print(f"{name} {len(group)} 題，自報信心度平均 {avg:.1f}")

    print("自報分數   題數  平均自報  實際正確率  落差")
    gap_sum = 0
    for b, n, avg, acc in bin_table(records):
        top = 100 if b == 90 else b + 9
        print(f"{b:3}~{top:<3}   {n:4}  {avg:7.1f}  {acc:9.1f}%"
              f"  {avg - acc:+5.1f}")
        gap_sum += abs(avg - acc) * n           # 題數多的箱子比較重
    print(f"平均落差（依題數加權）：{gap_sum / len(records):.1f} 分")
