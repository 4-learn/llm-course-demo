# 第 2 份綜合作業：Langflow 自訂元件「ESP32 拍照」（Agent 的工具）
# 用法：New Custom Component → Code → Ctrl+A 全刪 → 貼上本檔全部內容 → Check & Save → 打開 Tool Mode
# 這個檔案是貼進 Langflow 用的，不能直接用 python 執行

import requests

from lfx.custom.custom_component.component import Component
from lfx.io import MessageTextInput, Output
from lfx.schema.message import Message

URL = "http://127.0.0.1:8032"     # 假 ESP32；真板子換成它的網址（或 tunnel 網址）
KEY = "esp32-demo-key"            # 網址和金鑰寫死在程式裡，不讓模型決定（第 19 講）
SIZES = ["small", "large"]        # 白名單


class ESP32Camera(Component):
    display_name = "ESP32 拍照"
    description = "叫 ESP32-CAM 拍一張照片。參數 size 只能是 small 或 large；預設一律 small，只有使用者說「清楚」「大張」「高畫質」才用 large。"
    name = "ESP32Camera"
    inputs = [MessageTextInput(name="size", display_name="尺寸", value="small", tool_mode=True)]
    outputs = [Output(display_name="結果", name="result", method="take_photo")]

    def take_photo(self) -> Message:
        size = self.size
        if size not in SIZES:                       # 模型給的參數先過白名單
            return Message(text="拍照失敗：size 只能是 small 或 large")
        try:
            r = requests.get(URL + "/capture", params={"size": size},
                             headers={"X-API-Key": KEY}, timeout=10)
        except requests.exceptions.RequestException:
            return Message(text="拍照失敗：連不上 ESP32")
        if r.status_code != 200:
            return Message(text="拍照失敗：HTTP " + str(r.status_code))
        return Message(text="拍好了：" + size + "，" + str(len(r.content)) + " bytes，HTTP 200")
