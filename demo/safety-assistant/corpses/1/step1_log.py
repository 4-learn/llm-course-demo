"""步驟 1：查違規 Log。每區每月違規幾次？（不用 API key）

違規 Log 是 YOLO 偵測影片後存下來的告警（綜合 Workshop 2 那套系統）。
在 repo 根目錄執行：
    python demo/safety-assistant/step1_log.py
"""
import safety_tools as st

for month in ["2026-11", "2026-12"]:
    for area in ["A", "B", "C"]:
        n = st.count_violations(area, month)
        print(month, area, "區：違規", n, "次")
