"""選修 E14 最小範例：一個一個試，誰先回就用誰；都失敗就用規則版。

三個「服務」都是普通的 Python 函式（【模擬】，不連網）：
    raise TimeoutError     假裝等太久
    raise ConnectionError  假裝連不上
for … else：迴圈「沒被 break」跑完，才會進 else。
只用標準函式庫。在 repo 根目錄執行：
    python basics/be14_try_in_order.py
"""

def cloud(q):                 # 假雲端：等太久
    raise TimeoutError("等超過 2 秒")

def local(q):                 # 假地端：連不上
    raise ConnectionError("Connection refused")

def rule(q):                  # 規則版：固定訊息，一定成功
    return "模型連不上，已記下，請找值班人員"

chain = [("雲端", cloud), ("地端", local)]
for who, ask in chain:        # 照順序一個一個試
    try:
        text = ask("哪條線先處理？")
        break                 # 成功 → 跳出迴圈，不再往下試
    except TimeoutError as err:
        print("1.", who, "逾時：", err)
    except ConnectionError as err:
        print("2.", who, "連不上：", err)
else:                         # 沒有 break（全部失敗）才會來這裡
    who, text = "規則版", rule("哪條線先處理？")
print("3. 回答的是", who, "→", text)
print("4.", issubclass(TimeoutError, OSError),
      issubclass(ConnectionError, OSError))
