"""選修 E17：動作白名單＋待確認佇列（模擬 LED，不接 ESP32-CAM）。

模型只能「提議」動作：不在白名單 → 擋下；在白名單 → 先排隊，
人員確認（confirm）才真的執行；同一個編號只能用一次。
LED 是 Python dict（模擬）；只用標準函式庫。在 repo 根目錄執行：
    python demo/action-confirm/p18_whitelist.py
"""

from enum import Enum


class Action(Enum):                  # 白名單
    LED_ON = "led_on"
    LED_OFF = "led_off"


LED = {"led": False, "runs": 0}      # 模擬 LED＋真的執行了幾次
PENDING = {}                         # 待確認佇列：編號 → 動作
COUNTER = [0]                        # 發編號用


def propose(text):
    try:
        action = Action(text)        # 不在白名單 → ValueError
    except ValueError:
        return f"BLOCK: {text!r} 不在白名單"
    COUNTER[0] += 1
    pid = f"a{COUNTER[0]:05x}"       # a00001、a00002…
    PENDING[pid] = action            # 只排隊，還沒執行
    return f"PENDING {pid}: {action.value}（等待人員確認）"


def confirm(pid):
    action = PENDING.pop(pid, None)  # 拿出來＝用掉這個編號
    if action is None:
        return 404                   # 沒有／已用過
    LED["led"] = action is Action.LED_ON   # 這時才動手
    LED["runs"] += 1
    return {"led": LED["led"]}


if __name__ == "__main__":
    print(propose("led_on"))
    print(propose("delete_all"))
    print("確認前 LED:", LED)
    print("confirm ->", confirm("a00001"))
    print("confirm again ->", confirm("a00001"))
    print("確認後 LED:", LED, "| 佇列:", PENDING)
