"""選修 E17 最小範例：enum.Enum 把「可以做的動作」寫死成一張清單。

像餐廳的固定菜單：點菜單上沒有的，店員直接說「沒有這道」。
只用標準函式庫。在 repo 根目錄執行：
    python basics/be17_enum_action.py
"""

from enum import Enum


class Action(Enum):       # 白名單：只有兩個動作
    LED_ON = "led_on"
    LED_OFF = "led_off"


print("1.", Action("led_on"))        # 用值找成員
print("2.", Action("led_on").value)  # 取回字串
print("3.", [a.value for a in Action])  # 整張清單

for text in ["led_off", "delete_all"]:  # 模型的回覆
    try:
        a = Action(text)     # 清單外 → ValueError
        print("4. 允許", a.name)
    except ValueError as e:
        print("4. 擋下", e)
