# 第 23 講：Langflow 自訂元件「查一項」（Loop 每圈處理一項）
# 用法：New Custom Component → Code → Ctrl+A 全刪 → 貼上本檔全部內容 → Check & Save
# 這個檔案是貼進 Langflow 用的，不能直接用 python 執行

from lfx.custom.custom_component.component import Component
from lfx.io import DataInput, Output
from lfx.schema.data import Data

FACTS = {"交通": "高鐵約 1.5 小時、台鐵約 4 小時", "夜市": "六合夜市、瑞豐夜市"}


class LookupOne(Component):
    display_name = "查一項"
    description = "迴圈本體：一次處理一個子問題，回傳 {index, status, answer}。"
    name = "LookupOne"
    inputs = [DataInput(name="item", display_name="一個子問題")]
    outputs = [Output(display_name="結果", name="result", method="lookup")]

    def lookup(self) -> Data:
        d = self.item.data
        for key, answer in FACTS.items():
            if key in d["text"]:
                return Data(data={"index": d["index"], "status": "ok", "answer": answer, "skipped": d["skipped"]})
        return Data(data={"index": d["index"], "status": "not_found", "answer": None, "skipped": d["skipped"]})
