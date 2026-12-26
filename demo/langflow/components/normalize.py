# 第 21 講：Langflow 自訂元件「清理空白」（同 nodes.py 的 normalize）
# 用法：New Custom Component → Code → Ctrl+A 全刪 → 貼上本檔全部內容 → Check & Save
# 這個檔案是貼進 Langflow 用的，不能直接用 python 執行

from lfx.custom.custom_component.component import Component
from lfx.io import MessageTextInput, Output
from lfx.schema.message import Message


class Normalize(Component):
    display_name = "清理空白"
    description = "節點 1：把各種空白（半形、全形、Tab）收成一個半形空格；只有空白就變成空字串。"
    name = "Normalize"
    inputs = [MessageTextInput(name="text", display_name="原始輸入")]
    outputs = [Output(display_name="清理後", name="clean", method="normalize")]

    def normalize(self) -> Message:
        clean = " ".join(self.text.split())       # 同 nodes.py 的 normalize()
        self.status = repr(clean)
        return Message(text=clean)
