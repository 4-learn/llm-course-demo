# 第 19 講：Langflow 自訂元件「查訂單」（呼叫 order_service.py 開在 8018 的 API）
# 用法：New Custom Component → Code → Ctrl+A 全刪 → 貼上本檔全部內容 → Check & Save
# 這個檔案是貼進 Langflow 用的，不能直接用 python 執行

import requests

from lfx.custom.custom_component.component import Component
from lfx.io import MessageTextInput, Output
from lfx.schema.message import Message

BASE = "http://127.0.0.1:8018/orders/"   # 網址寫死，不讓模型決定
USER = "U01"                              # 身分由程式給，不讓模型決定


class OrderLookup(Component):
    display_name = "查訂單"
    description = "查目前登入使用者的訂單狀態。參數 order_id 格式為 ORD- 加 4 位數字。"
    name = "OrderLookup"
    inputs = [MessageTextInput(name="order_id", display_name="訂單編號", tool_mode=True)]
    outputs = [Output(display_name="結果", name="result", method="lookup")]

    def lookup(self) -> Message:
        r = requests.get(BASE + self.order_id,      # 模型只給 order_id
                         params={"user": USER},     # 身分由程式加上
                         timeout=5)
        # 200、422、404 都是服務照契約的回應，原樣交給 Agent
        return Message(text="HTTP " + str(r.status_code) + " " + r.text)
