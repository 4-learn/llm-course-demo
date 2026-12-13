"""LoRA 為什麼省：數一數一層要訓練多少個參數（純算術，不訓練）。

一層權重是 d × d 的表格。全量微調要改整張表；
LoRA 凍結原表，只訓練兩張細長表 A（d × r）和 B（r × d）。
在 repo 根目錄執行：
    python demo/finetuning-data-check/lora_params.py
"""

d = 4096                     # 一層的寬度（示意用的常見大小）
full = d * d                 # 全量微調：整張表
print(f"全量微調：{full:,} 個參數")

for r in (8, 16, 64):        # r = rank，LoRA 的「細長」程度
    lora = d * r + r * d     # A 和 B 兩張表加起來
    print(f"LoRA r={r:<2}：{lora:,} 個（{lora / full:.2%}）")
