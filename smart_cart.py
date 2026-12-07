import csv
import os
import unicodedata
from datetime import datetime

RECORD_FILE = "消費記錄.csv"
CSV_HEADER = ["日期時間", "商品名稱", "單價", "數量", "小計"]


def display_width(text):
    return sum(2 if unicodedata.east_asian_width(c) in ("W", "F") else 1 for c in text)


def pad(text, width, align="left"):
    space = max(width - display_width(text), 0)
    if align == "right":
        return " " * space + text
    return text + " " * space


def input_number(prompt, number_type=float, minimum=0, allow_equal=False):
    while True:
        raw = input(prompt).strip()
        try:
            value = number_type(raw)
        except ValueError:
            print("  ⚠ 請輸入有效的數字！")
            continue
        if value < minimum or (value == minimum and not allow_equal):
            print(f"  ⚠ 數值必須大於 {minimum}！")
            continue
        return value


def fmt_money(value):
    if float(value).is_integer():
        return f"{int(value):,}"
    return f"{value:,.2f}"


class ShoppingCart:
    def __init__(self):
        self.items = []

    def add_item(self, name, price, qty):
        for item in self.items:
            if item["name"] == name and item["price"] == price:
                item["qty"] += qty
                return
        self.items.append({"name": name, "price": price, "qty": qty})

    def remove_item(self, index):
        return self.items.pop(index)

    def update_qty(self, index, qty):
        self.items[index]["qty"] = qty

    def clear(self):
        self.items.clear()

    def total(self):
        return sum(i["price"] * i["qty"] for i in self.items)

    def is_empty(self):
        return len(self.items) == 0

    def show(self):
        if self.is_empty():
            print("\n🛒 購物車目前是空的。")
            return
        w_no, w_name, w_price, w_qty, w_sub = 4, 20, 10, 6, 12
        line = "=" * (w_no + w_name + w_price + w_qty + w_sub + 4)
        print("\n" + line)
        print(
            pad("編號", w_no) + " "
            + pad("商品名稱", w_name) + " "
            + pad("單價", w_price, "right") + " "
            + pad("數量", w_qty, "right") + " "
            + pad("小計", w_sub, "right")
        )
        print("-" * len(line))
        for idx, item in enumerate(self.items, start=1):
            subtotal = item["price"] * item["qty"]
            print(
                pad(str(idx), w_no) + " "
                + pad(item["name"], w_name) + " "
                + pad(fmt_money(item["price"]), w_price, "right") + " "
                + pad(str(item["qty"]), w_qty, "right") + " "
                + pad(fmt_money(subtotal), w_sub, "right")
            )
        print(line)
        print(pad("總金額：", w_no + w_name + w_price + w_qty + 3, "right")
              + " " + pad(fmt_money(self.total()), w_sub, "right"))
        print(line)


def save_records(cart):
    file_exists = os.path.exists(RECORD_FILE)
    now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    with open(RECORD_FILE, "a", newline="", encoding="utf-8-sig") as f:
        writer = csv.writer(f)
        if not file_exists:
            writer.writerow(CSV_HEADER)
        for item in cart.items:
            writer.writerow([now, item["name"], item["price"], item["qty"],
                             item["price"] * item["qty"]])


def load_records():
    if not os.path.exists(RECORD_FILE):
        return []
    with open(RECORD_FILE, "r", newline="", encoding="utf-8-sig") as f:
        return list(csv.DictReader(f))


def show_history():
    records = load_records()
    if not records:
        print("\n📒 目前還沒有任何消費記錄。")
        return

    w_time, w_name, w_price, w_qty, w_sub = 19, 20, 10, 6, 12
    line = "=" * (w_time + w_name + w_price + w_qty + w_sub + 4)
    print("\n" + line)
    print(
        pad("日期時間", w_time) + " "
        + pad("商品名稱", w_name) + " "
        + pad("單價", w_price, "right") + " "
        + pad("數量", w_qty, "right") + " "
        + pad("小計", w_sub, "right")
    )
    print("-" * len(line))
    total = 0
    daily = {}
    for r in records:
        sub = float(r["小計"])
        total += sub
        day = r["日期時間"][:10]
        daily[day] = daily.get(day, 0) + sub
        print(
            pad(r["日期時間"], w_time) + " "
            + pad(r["商品名稱"], w_name) + " "
            + pad(fmt_money(float(r["單價"])), w_price, "right") + " "
            + pad(r["數量"], w_qty, "right") + " "
            + pad(fmt_money(sub), w_sub, "right")
        )
    print(line)
    print(f"📊 累計消費總額：{fmt_money(total)} 元（共 {len(records)} 筆）")
    print("📅 每日消費統計：")
    for day in sorted(daily):
        print(f"   {day}  {fmt_money(daily[day])} 元")


def action_add(cart):
    print("\n--- 新增商品 ---")
    name = input("商品名稱：").strip()
    if not name:
        print("  ⚠ 商品名稱不能空白！")
        return
    price = input_number("單價：", float, 0)
    qty = input_number("數量：", int, 0)
    cart.add_item(name, price, qty)
    print(f"✅ 已加入：{name} × {qty}")


def choose_index(cart, prompt):
    cart.show()
    if cart.is_empty():
        return None
    idx = input_number(prompt, int, 0)
    if idx > len(cart.items):
        print("  ⚠ 編號不存在！")
        return None
    return idx - 1


def action_update(cart):
    idx = choose_index(cart, "要修改的商品編號：")
    if idx is None:
        return
    qty = input_number("新的數量：", int, 0)
    cart.update_qty(idx, qty)
    print("✅ 數量已更新。")


def action_remove(cart):
    idx = choose_index(cart, "要刪除的商品編號：")
    if idx is None:
        return
    item = cart.remove_item(idx)
    print(f"🗑 已刪除：{item['name']}")


def action_checkout(cart):
    if cart.is_empty():
        print("\n🛒 購物車是空的，無法結帳。")
        return
    cart.show()
    total = cart.total()
    print(f"\n💰 應付金額：{fmt_money(total)} 元")

    while True:
        paid = input_number("請輸入付款金額（輸入 0 取消結帳）：", float, 0, allow_equal=True)
        if paid == 0:
            print("已取消結帳。")
            return
        if paid < total:
            print(f"  ⚠ 金額不足，還差 {fmt_money(total - paid)} 元！")
            continue
        break

    change = paid - total
    print("\n" + "=" * 30)
    print(f"  應付金額：{fmt_money(total):>12} 元")
    print(f"  實付金額：{fmt_money(paid):>12} 元")
    print(f"  找　　零：{fmt_money(change):>12} 元")
    print("=" * 30)
    save_records(cart)
    print(f"📝 已寫入消費記錄（{RECORD_FILE}）。謝謝光臨！")
    cart.clear()


def main():
    cart = ShoppingCart()
    menu = (
        "\n========== 智慧購物車與消費記帳系統 ==========\n"
        " 1. 新增商品\n"
        " 2. 查看購物車\n"
        " 3. 修改商品數量\n"
        " 4. 刪除商品\n"
        " 5. 清空購物車\n"
        " 6. 結帳\n"
        " 7. 查看消費記錄\n"
        " 0. 離開\n"
        "=============================================="
    )
    while True:
        print(menu)
        choice = input("請選擇功能：").strip()
        if choice == "1":
            action_add(cart)
        elif choice == "2":
            cart.show()
        elif choice == "3":
            action_update(cart)
        elif choice == "4":
            action_remove(cart)
        elif choice == "5":
            cart.clear()
            print("🧹 購物車已清空。")
        elif choice == "6":
            action_checkout(cart)
        elif choice == "7":
            show_history()
        elif choice == "0":
            print("👋 再見！")
            break
        else:
            print("  ⚠ 無效的選項，請重新輸入。")


if __name__ == "__main__":
    main()