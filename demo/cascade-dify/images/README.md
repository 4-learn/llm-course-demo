# demo/cascade-dify/images/

有設 `DETECT_URL` 時，`flow_engine.py` 會把這裡的 `e01.jpg`…`e05.jpg` 逐張 POST 給偵測服務。

- 圖從〈影像AI進階實戰〉Action 3 拿：`data/defect/ok.jpg`、`data/defect/stain.jpg`，或 `tools/dataset.py` 下載的 MSDD 測試集挑幾張。
- 也可以放別的資料夾，用 `CASCADE_IMAGES=/路徑` 指過去。
- 至少挑一張「分數剛好壓在 0.39 或 0.68 附近」的，兩版對照才看得出 IF/ELSE 的符號有沒有設錯。
- 本 repo 不附圖（版權與檔案大小）；沒設 `DETECT_URL` 時用 `five.csv` 的合成分數（模擬）。
