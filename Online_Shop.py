import json
import hashlib
from pathlib import Path
from datetime import datetime
BASE_DIR = Path(__file__).resolve().parent
ADMIN_FILE = BASE_DIR / "admin.json"
USERS_FILE = BASE_DIR / "users.json"
PRODUCTS_FILE = BASE_DIR / "products.json"
ORDERS_FILE = BASE_DIR / "orders.json"
class JSONStore:
    @staticmethod
    def load(file_path, default):
        if not file_path.exists():
            return default
        try:
            with file_path.open("r", encoding="utf-8") as file:
                return json.load(file)
        except (json.JSONDecodeError, OSError):
            print(f"خطا در خواندن فایل {file_path.name}; مقدار پیش‌فرض استفاده می‌شود.")
            return default
    @staticmethod
    def save(file_path, data):
        temporary_file = file_path.with_suffix(file_path.suffix + ".tmp")
        try:
            with temporary_file.open("w", encoding="utf-8") as file:
                json.dump(data, file, ensure_ascii=False, indent=4)
            temporary_file.replace(file_path)
        except OSError as error:
            print(f"خطا در ذخیره‌سازی {file_path.name}: {error}")
class Product:
    def __init__(self, product_id, name, price, quantity):
        self.id = product_id
        self.name = name
        self.price = price
        self.quantity = quantity
    def to_dict(self):
        return {
            "id": self.id,
            "name": self.name,
            "price": self.price,
            "quantity": self.quantity
        }
class Admin:
    def __init__(self):
        self.products = JSONStore.load(PRODUCTS_FILE, [])
        self.users = JSONStore.load(USERS_FILE, [])
        self.orders = JSONStore.load(ORDERS_FILE, [])
    def refresh_data(self):
        self.products = JSONStore.load(PRODUCTS_FILE, [])
        self.users = JSONStore.load(USERS_FILE, [])
        self.orders = JSONStore.load(ORDERS_FILE, [])
    def login(self):
        credentials = JSONStore.load(ADMIN_FILE, {})
        if not credentials:
            print("فایل admin.json موجود نیست یا معتبر نیست.")
            print("این فایل را کنار main.py قرار دهید.")
            return False
        username = input("نام کاربری مدیر: ").strip()
        password = input("رمز عبور مدیر: ")
        if (username == credentials.get("username")
                and password == credentials.get("password")):
            print("ورود مدیر موفق بود.")
            return True
        print("نام کاربری یا رمز عبور مدیر اشتباه است.")
        return False
    def show_products(self):
        self.refresh_data()
        print("\n--- فهرست محصولات ---")
        if not self.products:
            print("هنوز محصولی ثبت نشده است.")
            return
        print(f"{'ID':<6}{'نام محصول':<24}{'قیمت':<16}{'موجودی':<10}")
        print("-" * 56)
        for item in self.products:
            print(f"{item['id']:<6}{item['name']:<24}"
                  f"{item['price']:<16}{item['quantity']:<10}")

    def add_product(self):
        self.refresh_data()
        name = input("نام محصول: ").strip()
        if not name:
            print("نام محصول نمی‌تواند خالی باشد.")
            return
        price = read_int("قیمت محصول: ", minimum=1)
        quantity = read_int("تعداد موجودی: ", minimum=0)
        if price is None or quantity is None:
            return
        new_id = max((p["id"] for p in self.products), default=0) + 1
        product = Product(new_id, name, price, quantity)
        self.products.append(product.to_dict())
        JSONStore.save(PRODUCTS_FILE, self.products)
        print(f"محصول با شناسه {new_id} ثبت شد.")
    def delete_product(self):
        self.refresh_data()
        product_id = read_int("شناسه محصول برای حذف: ", minimum=1)
        if product_id is None:
            return
        for product in self.products:
            if product["id"] == product_id:
                self.products.remove(product)
                JSONStore.save(PRODUCTS_FILE, self.products)
                print("محصول حذف شد.")
                return
        print("محصولی با این شناسه پیدا نشد.")
    def update_product(self):
        self.refresh_data()
        product_id = read_int("شناسه محصول برای ویرایش: ", minimum=1)
        if product_id is None:
            return
        product = next((p for p in self.products if p["id"] == product_id), None)
        if product is None:
            print("محصولی با این شناسه پیدا نشد.")
            return
        while True:
            print("\n1. تغییر نام\n2. تغییر قیمت\n3. تغییر موجودی\n0. بازگشت")
            choice = input("انتخاب شما: ").strip()
            if choice == "1":
                new_name = input("نام جدید: ").strip()
                if new_name:
                    product["name"] = new_name
                    print("نام محصول تغییر کرد.")
                else:
                    print("نام نمی‌تواند خالی باشد.")
            elif choice == "2":
                new_price = read_int("قیمت جدید: ", minimum=1)
                if new_price is not None:
                    product["price"] = new_price
                    print("قیمت محصول تغییر کرد.")
            elif choice == "3":
                new_quantity = read_int("موجودی جدید: ", minimum=0)
                if new_quantity is not None:
                    product["quantity"] = new_quantity
                    print("موجودی محصول تغییر کرد.")
            elif choice == "0":
                break
            else:
                print("گزینه نامعتبر است.")
            JSONStore.save(PRODUCTS_FILE, self.products)
    def show_users(self):
        self.refresh_data()
        print("\n--- کاربران ثبت‌نام‌شده ---")
        if not self.users:
            print("هنوز کاربری ثبت‌نام نکرده است.")
            return
        for number, user in enumerate(self.users, start=1):
            print(f"{number}. {user['username']}")
    def show_purchases(self):
        self.refresh_data()
        print("\n--- تاریخچه تمام خریدها ---")
        if not self.orders:
            print("هنوز خریدی ثبت نشده است.")
            return

        for order in self.orders:
            print(f"\nکاربر: {order['username']}")
            print(f"تاریخ: {order.get('date', 'نامشخص')}")
            for item in order["products"]:
                print(f"محصول: {item['name']} | تعداد: {item['quantity']} "
                      f"| مبلغ: {item['price'] * item['quantity']}")
            print(f"مبلغ کل: {order['total']}")
class User:
    def __init__(self):
        self.users = JSONStore.load(USERS_FILE, [])
    @staticmethod
    def hash_password(password):
        return hashlib.sha256(password.encode("utf-8")).hexdigest()
    def signup(self):
        self.users = JSONStore.load(USERS_FILE, [])
        username = input("نام کاربری: ").strip()
        password = input("رمز عبور: ")
        if not username or not password:
            print("نام کاربری و رمز عبور نباید خالی باشند.")
            return False
        if any(user["username"].casefold() == username.casefold()
               for user in self.users):
            print("این نام کاربری قبلاً ثبت شده است.")
            return False
        self.users.append({
            "username": username,
            "password": self.hash_password(password)
        })
        JSONStore.save(USERS_FILE, self.users)
        print("ثبت‌نام با موفقیت انجام شد.")
        return True
    def login(self):
        self.users = JSONStore.load(USERS_FILE, [])
        username = input("نام کاربری: ").strip()
        password = input("رمز عبور: ")
        password_hash = self.hash_password(password)
        for user in self.users:
            if (user["username"].casefold() == username.casefold()
                    and user["password"] == password_hash):
                print(f"خوش آمدی {user['username']}!")
                return user["username"]
        print("نام کاربری یا رمز عبور اشتباه است.")
        return None
class Shop:
    def __init__(self, username):
        self.username = username
        self.cart = {}  # ساختار: {product_id: quantity}
    def get_products(self):
        return JSONStore.load(PRODUCTS_FILE, [])
    def show_products(self):
        products = self.get_products()
        print("\n--- محصولات فروشگاه ---")
        if not products:
            print("در حال حاضر محصولی موجود نیست.")
            return
        print(f"{'ID':<6}{'نام محصول':<24}{'قیمت':<16}{'موجودی':<14}")
        print("-" * 60)
        for product in products:
            stock = str(product["quantity"]) if product["quantity"] > 0 else "ناموجود"
            print(f"{product['id']:<6}{product['name']:<24}"
                  f"{product['price']:<16}{stock:<14}")
    def add_to_cart(self):
        products = self.get_products()
        product_id = read_int("شناسه محصول: ", minimum=1)
        quantity = read_int("تعداد موردنظر: ", minimum=1)
        if product_id is None or quantity is None:
            return
        product = next((p for p in products if p["id"] == product_id), None)
        if product is None:
            print("محصول پیدا نشد.")
            return
        already_in_cart = self.cart.get(product_id, 0)
        if product["quantity"] < already_in_cart + quantity:
            print("موجودی کافی نیست.")
            return
        self.cart[product_id] = already_in_cart + quantity
        print("محصول به سبد خرید اضافه شد. موجودی هنوز کم نشده است.")
    def show_cart(self):
        products = self.get_products()
        print("\n--- سبد خرید ---")
        if not self.cart:
            print("سبد خرید خالی است.")
            return
        total = 0
        for product_id, quantity in self.cart.items():
            product = next((p for p in products if p["id"] == product_id), None)
            if product is None:
                continue
            line_total = product["price"] * quantity
            total += line_total
            print(f"{product['name']} | تعداد: {quantity} | مبلغ: {line_total}")
        print(f"مبلغ کل: {total}")
    def remove_from_cart(self):
        product_id = read_int("شناسه محصول برای حذف از سبد: ", minimum=1)
        if product_id is None:
            return
        if product_id in self.cart:
            del self.cart[product_id]
            print("محصول از سبد خرید حذف شد.")
        else:
            print("این محصول در سبد خرید شما نیست.")
    def checkout(self):
        if not self.cart:
            print("سبد خرید خالی است.")
            return
        products = self.get_products()
        for product_id, quantity in self.cart.items():
            product = next((p for p in products if p["id"] == product_id), None)
            if product is None or product["quantity"] < quantity:
                print("موجودی یکی از محصولات کافی نیست؛ سبد خرید را اصلاح کنید.")
                return
        total = 0
        order_items = []
        for product_id, quantity in self.cart.items():
            product = next(p for p in products if p["id"] == product_id)
            line_total = product["price"] * quantity
            total += line_total
            order_items.append({
                "product_id": product_id,
                "name": product["name"],
                "quantity": quantity,
                "price": product["price"]
            })
        print(f"مبلغ نهایی خرید: {total}")
        confirm = input("آیا خرید را تأیید می‌کنید؟ (y/n): ").strip().lower()
        if confirm != "y":
            print("خرید لغو شد؛ موجودی تغییری نکرد.")
            return
        for product in products:
            if product["id"] in self.cart:
                product["quantity"] -= self.cart[product["id"]]
        JSONStore.save(PRODUCTS_FILE, products)
        orders = JSONStore.load(ORDERS_FILE, [])
        orders.append({
            "username": self.username,
            "products": order_items,
            "total": total,
            "date": datetime.now().astimezone().isoformat(timespec="seconds")
        })
        JSONStore.save(ORDERS_FILE, orders)
        self.cart.clear()
        print("خرید با موفقیت ثبت شد.")
    def purchase_history(self):
        orders = JSONStore.load(ORDERS_FILE, [])
        my_orders = [order for order in orders
                     if order["username"] == self.username]
        print("\n--- تاریخچه خریدهای من ---")
        if not my_orders:
            print("هنوز خریدی انجام نداده‌اید.")
            return
        for order in my_orders:
            print(f"\nتاریخ: {order.get('date', 'نامشخص')}")
            for item in order["products"]:
                line_total = item["price"] * item["quantity"]
                print(f"{item['name']} | تعداد: {item['quantity']} "
                      f"| مبلغ: {line_total}")
            print(f"مبلغ کل سفارش: {order['total']}")
    def search_products(self):
        keyword = input("نام یا بخشی از نام محصول: ").strip().casefold()
        matches = [p for p in self.get_products()
                   if keyword in p["name"].casefold()]
        if not matches:
            print("محصولی پیدا نشد.")
            return
        for product in matches:
            print(f"{product['id']} | {product['name']} | "
                  f"{product['price']} | موجودی: {product['quantity']}")
    def sort_products_by_price(self):
        products = sorted(self.get_products(), key=lambda p: p["price"])
        for product in products:
            print(f"{product['name']} | قیمت: {product['price']}")
    def logout(self):
        self.cart.clear()
        print("از حساب کاربری خارج شدید؛ سبد خرید این نشست پاک شد.")
def read_int(prompt, minimum=None):
    """دریافت عدد صحیح و کنترل خطا و حداقل مقدار مجاز."""
    try:
        value = int(input(prompt))
        if minimum is not None and value < minimum:
            print(f"عدد باید حداقل {minimum} باشد.")
            return None
        return value
    except ValueError:
        print("لطفاً یک عدد صحیح وارد کنید.")
        return None
def admin_menu():
    admin = Admin()
    if not admin.login():
        return
    while True:
        print("""
========== پنل مدیریت ==========
1. نمایش محصولات
2. افزودن محصول
3. حذف محصول
4. ویرایش محصول
5. نمایش کاربران
6. نمایش تاریخچه خریدها
0. خروج از پنل مدیر
===============================
""")
        choice = input("انتخاب شما: ").strip()
        if choice == "1":
            admin.show_products()
        elif choice == "2":
            admin.add_product()
        elif choice == "3":
            admin.delete_product()
        elif choice == "4":
            admin.update_product()
        elif choice == "5":
            admin.show_users()
        elif choice == "6":
            admin.show_purchases()
        elif choice == "0":
            print("از پنل مدیریت خارج شدید.")
            break
        else:
            print("گزینه نامعتبر است.")
def user_menu():
    user_manager = User()
    while True:
        print("""
========== منوی کاربران ==========
1. ورود
2. ثبت‌نام
0. بازگشت
=================================
""")
        choice = input("انتخاب شما: ").strip()
        if choice == "1":
            username = user_manager.login()
            if username:
                shop_menu(username)
        elif choice == "2":
            user_manager.signup()
        elif choice == "0":
            break
        else:
            print("گزینه نامعتبر است.")
def shop_menu(username):
    shop = Shop(username)
    while True:
        print(f"""
========== فروشگاه ({username}) ==========
1. نمایش محصولات
2. افزودن به سبد خرید
3. نمایش سبد خرید
4. حذف از سبد خرید
5. نهایی کردن خرید
6. تاریخچه خریدهای من
7. جست‌وجوی محصول
8. مرتب‌سازی بر اساس قیمت
0. خروج از حساب
========================================
""")
        choice = input("انتخاب شما: ").strip()
        if choice == "1":
            shop.show_products()
        elif choice == "2":
            shop.add_to_cart()
        elif choice == "3":
            shop.show_cart()
        elif choice == "4":
            shop.remove_from_cart()
        elif choice == "5":
            shop.checkout()
        elif choice == "6":
            shop.purchase_history()
        elif choice == "7":
            shop.search_products()
        elif choice == "8":
            shop.sort_products_by_price()
        elif choice == "0":
            shop.logout()
            break
        else:
            print("گزینه نامعتبر است.")
def initialize_data_files():
    """ساخت فایل‌های داده‌ای خالی در اولین اجرا، در صورت نبودن آن‌ها."""
    for file_path in (USERS_FILE, PRODUCTS_FILE, ORDERS_FILE):
        if not file_path.exists():
            JSONStore.save(file_path, [])
def main():
    initialize_data_files()
    while True:
        print("""
============= فروشگاه آنلاین =============
1. مدیر
2. کاربر
0. خروج
==========================================
""")
        choice = input("انتخاب شما: ").strip()
        if choice == "1":
            admin_menu()
        elif choice == "2":
            user_menu()
        elif choice == "0":
            print("برنامه بسته شد. موفق باشید!")
            break
        else:
            print("گزینه نامعتبر است؛ دوباره تلاش کنید.")
if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\nبرنامه توسط کاربر متوقف شد.")