"""這具壞了：corpses/l06/total.py

結帳：每樣商品「單價 × 數量」加起來，未滿 500 元加運費 60 元。
這次不自己改，請 OpenCode 修。只准它改這個檔案。
"""


def total(items):
    money = 0
    for name, price, qty in items:
        money = price * qty
    if money < 500:
        money += 60          # 未滿 500 元加運費
    return money
