# demo/rag-taiwan：第 12 講「換成真實資料：台灣交通」

- `taiwan_transport.jsonl`：51 段，取自 17 篇中文維基百科條目（統聯客運、國光客運、台灣高鐵、自強號列車、普悠瑪列車、悠遊卡……）。
  - 來源：Hugging Face 資料集 [`yuhuanstudio/wikipedia-zh-tw`](https://huggingface.co/datasets/yuhuanstudio/wikipedia-zh-tw)（中文維基百科）。
  - 授權：**CC BY-SA 4.0**。每段的 `url` 欄是原條目網址；使用要標出處，改作要用同樣授權。本檔同樣以 CC BY-SA 4.0 釋出。
  - 處理：每篇取開頭幾段，去掉標題、條列、表格列；另加入提到「騰雲座艙」的段落。2026-12-16 製作。
- `peek_hf_dataset.py`（選做）：用 `datasets` 下載 `Heng666/Traditional_Chinese-aya_collection`（aya_dataset，apache-2.0），數在地詞。【實測】2026-12-16 4-learn：4,909 筆；統聯 0、普悠瑪 0、騰雲座艙 0、高鐵 2；第一次約 7 秒、2.8 MB。
- `find_in_wiki.py`：找段落、附出處；找不到就說資料不足。不用模型。
- `ask_wiki.py`：同一題「直接問」與「先找段落再問」比較，用第 03 講的 Qwen2.5-0.5B-Instruct（本機 CPU）。

【實測】2026-12-16，4-learn（Ubuntu 24.04、4 核心、8 GB、無顯卡）：直接問三題全編（統聯→「國務院主辦的旅遊組織」、騰雲座艙→「成都的皇家宮殿」、鳴日號→「核潛艇」）；先給維基段落，統聯、騰雲座艙答對；鳴日號資料裡沒有，回「資料不足」且不呼叫模型。小模型沒有寫「來源：」，來源由程式附上。
