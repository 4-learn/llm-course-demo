# 第 23 講：Langflow 自訂元件「拆清單＋檢查」
# 用法：New Custom Component → Code → Ctrl+A 全刪 → 貼上本檔全部內容 → Check & Save
# 這個檔案是貼進 Langflow 用的，不能直接用 python 執行

import json
from lfx.custom.custom_component.component import Component
from lfx.io import MessageTextInput, Output
from lfx.schema.data import Data
from lfx.schema.dataframe import DataFrame
from lfx.schema.message import Message

MAX_ITEMS = 3


class SplitCheck(Component):
    display_name = "拆清單＋檢查"
    description = "用「；」拆成子問題清單；空的、不是文字的，在進迴圈前就擋下。最多處理 3 項。"
    name = "SplitCheck"
    inputs = [MessageTextInput(name="text", display_name="子問題（用；分隔）")]
    outputs = [Output(display_name="清單", name="items", method="build")]

    def build(self) -> DataFrame:
        items = [x.strip() for x in self.text.split("；") if x.strip()]
        if not items:
            raise ValueError("停在檢查：請補充想查詢的問題")
        skipped = len(items) - min(len(items), MAX_ITEMS)
        rows = [Data(data={"index": i, "text": t, "skipped": skipped}) for i, t in enumerate(items[:MAX_ITEMS], start=1)]
        self.status = f"共 {len(items)} 項，處理 {len(rows)} 項，略過 {len(items) - len(rows)} 項"
        return DataFrame(rows)
