import json
from pathlib import Path


DATA_DIR = Path(__file__).parent / "data"
PRODUCTS_FILE = DATA_DIR / "products.json"
USERS_FILE = DATA_DIR / "users.json"
ORDERS_FILE = DATA_DIR / "orders.json"
ADMIN_USERNAME = "admin"
ADMIN_PASSWORD = "1234"


def load_data(file_path, default):
    try:
        with open(file_path, "r", encoding="utf-8") as file:
            return json.load(file)
    except (FileNotFoundError, json.JSONDecodeError):
        return default


def save_data(file_path, data):
    with open(file_path, "w", encoding="utf-8") as file:
        json.dump(data, file, ensure_ascii=False, indent=4)


class Product:
    def __init__(self, code, title, price, stock):
        self.code = code
        self.title = title
        self.price = price
        self.stock = stock

    def to_dict(self):
        return {
            "code": self.code,
            "title": self.title,
            "price": self.price,
            "stock": self.stock
        }


class Customer:
    def __init__(self, username, password):
        self.username = username
        self.password = password
        self.cart = []

    def to_dict(self):
        return {"username": self.username, "password": self.password}


class Shop:
    def __init__(self):
        DATA_DIR.mkdir(exist_ok=True)
        self.products = load_data(PRODUCTS_FILE, [])
        self.users = load_data(USERS_FILE, [])
        self.orders = load_data(ORDERS_FILE, [])

    def save_all(self):
        save_data(PRODUCTS_FILE, self.products)
        save_data(USERS_FILE, self.users)
        save_data(ORDERS_FILE, self.orders)

    def show_products(self):
        print("\n--- Product List ---")
        if not self.products:
            print("No products have been added yet.")
            return
        for item in self.products:
            print(
                f"کد: {item['code']} | نام: {item['title']} | "
                f"Price: {item['price']} | Stock: {item['stock']}"
            )

    def add_product(self):
        try:
            code = input("Product code: ").strip()
            if any(p["code"] == code for p in self.products):
                print("This code is already in use.")
                return
            title = input("Product name: ").strip()
            price = int(input("Price: "))
            stock = int(input("Stock quantity: "))
            if not code or not title or price < 0 or stock < 0:
                print("The entered information is invalid.")
                return
            product = Product(code, title, price, stock)
            self.products.append(product.to_dict())
            self.save_all()
            print("Product added successfully.")
        except ValueError:
            print("Price and stock must be integers.")

    def edit_product(self):
        code = input("Product code to edit: ").strip()
        for item in self.products:
            if item["code"] == code:
                title = input(f"New name ({item['title']}): ").strip()
                price_text = input(f"New price ({item['price']}): ").strip()
                stock_text = input(f"New stock ({item['stock']}): ").strip()
                try:
                    if title:
                        item["title"] = title
                    if price_text:
                        item["price"] = int(price_text)
                    if stock_text:
                        item["stock"] = int(stock_text)
                    if item["price"] < 0 or item["stock"] < 0:
                        print("Price and stock cannot be negative.")
                        return
                    self.save_all()
                    print("Product information updated.")
                except ValueError:
                    print("Price and stock must be integers.")
                return
        print("No product found with this code.")

    def remove_product(self):
        code = input("Product code to delete: ").strip()
        for item in self.products:
            if item["code"] == code:
                self.products.remove(item)
                self.save_all()
                print("Product deleted.")
                return
        print("No product found with this code.")

    def register(self):
        username = input("Username: ").strip()
        if not username:
            print("Username cannot be empty.")
            return
        if any(user["username"] == username for user in self.users):
            print("This username is already registered.")
            return
        password = input("Password: ").strip()
        if not password:
            print("Password cannot be empty.")
            return
        customer = Customer(username, password)
        self.users.append(customer.to_dict())
        self.save_all()
        print("Registration completed.")

    def login(self):
        username = input("Username: ").strip()
        password = input("Password: ").strip()
        for user in self.users:
            if user["username"] == username and user["password"] == password:
                print(f"Welcome {username}")
                self.customer_menu(username)
                return
        print("Incorrect username or password.")

    def customer_menu(self, username):
        cart = []
        while True:
            print("\n--- USER PANEL ---")
            print("1. Show products")
            print("2. Add to cart")
            print("3. View cart")
            print("4. Remove from cart")
            print("5. Checkout")
            print("6. Purchase history")
            print("0. Log out")
            choice = input("Choose: ").strip()

            if choice == "1":
                self.show_products()
            elif choice == "2":
                self.add_to_cart(cart)
            elif choice == "3":
                self.show_cart(cart)
            elif choice == "4":
                self.remove_from_cart(cart)
            elif choice == "5":
                self.checkout(username, cart)
            elif choice == "6":
                self.purchase_history(username)
            elif choice == "0":
                break
            else:
                print("Invalid option.")

    def add_to_cart(self, cart):
        self.show_products()
        code = input("Product code: ").strip()
        try:
            amount = int(input("Quantity: "))
            product = next((p for p in self.products if p["code"] == code), None)
            if product is None:
                print("Product not found.")
            elif amount <= 0:
                print("Quantity must be greater than zero.")
            elif amount > product["stock"]:
                print("Not enough stock available.")
            else:
                line = next((x for x in cart if x["code"] == code), None)
                current_amount = line["quantity"] if line else 0
                if current_amount + amount > product["stock"]:
                    print("The total quantity exceeds available stock.")
                    return
                if line:
                    line["quantity"] += amount
                else:
                    cart.append({
                        "code": product["code"],
                        "title": product["title"],
                        "price": product["price"],
                        "quantity": amount
                    })
                print("Added to cart.")
        except ValueError:
            print("Quantity must be an integer.")

    def show_cart(self, cart):
        print("\n--- SHOPPING CART ---")
        if not cart:
            print("Your cart is empty.")
            return
        total = 0
        for line in cart:
            subtotal = line["price"] * line["quantity"]
            total += subtotal
            print(f"{line['title']} | Quantity: {line['quantity']} | مبلغ: {subtotal}")
        print("Total:", total)

    def remove_from_cart(self, cart):
        if not cart:
            print("Your cart is empty.")
            return
        code = input("Product code to remove from cart: ").strip()
        for line in cart:
            if line["code"] == code:
                cart.remove(line)
                print("Removed from cart.")
                return
        print("This product is not in your cart.")

    def checkout(self, username, cart):
        if not cart:
            print("Your cart is empty.")
            return
        for line in cart:
            product = next((p for p in self.products if p["code"] == line["code"]), None)
            if product is None or product["stock"] < line["quantity"]:
                print(f"Stock {line['title']} کافی نیست؛ Order was not placed.")
                return

        total = 0
        order_items = []
        for line in cart:
            product = next(p for p in self.products if p["code"] == line["code"])
            product["stock"] -= line["quantity"]
            total += line["price"] * line["quantity"]
            order_items.append(dict(line))

        order = {
            "username": username,
            "items": order_items,
            "total": total
        }
        self.orders.append(order)
        self.save_all()
        cart.clear()
        print(f"Order placed successfully. Final total: {total}")

    def purchase_history(self, username):
        print("\n--- PURCHASE HISTORY ---")
        found = False
        for number, order in enumerate(self.orders, start=1):
            if order["username"] == username:
                found = True
                print(f"Order {number} | Total: {order['total']}")
                for item in order["items"]:
                    print(f"  {item['title']} - Quantity: {item['quantity']}")
        if not found:
            print("No purchases yet.")

    def admin_panel(self):
        while True:
            print("\n--- ADMIN PANEL ---")
            print("1. Show products")
            print("2. افزودن محصول")
            print("3. Edit product")
            print("4. Delete product")
            print("5. Show users")
            print("6. Show orders")
            print("0. Exit")
            choice = input("Choose: ").strip()

            if choice == "1":
                self.show_products()
            elif choice == "2":
                self.add_product()
            elif choice == "3":
                self.edit_product()
            elif choice == "4":
                self.remove_product()
            elif choice == "5":
                print("\n--- REGISTERED USERS ---")
                if not self.users:
                    print("No users found.")
                for user in self.users:
                    print(user["username"])
            elif choice == "6":
                print("\n--- ALL ORDERS ---")
                if not self.orders:
                    print("No orders have been placed.")
                for order in self.orders:
                    print(f"User: {order['username']} | مبلغ: {order['total']}")
            elif choice == "0":
                break
            else:
                print("Invalid option.")

    def admin_login(self):
        username = input("Admin username: ").strip()
        password = input("Admin password: ").strip()
        if username == ADMIN_USERNAME and password == ADMIN_PASSWORD:
            print("Admin login successful.")
            self.admin_panel()
        else:
            print("Incorrect admin credentials.")

    def run(self):
        while True:
            print("\n========== NOVIN SHOP ==========")
            print("1. Admin login")
            print("2. User registration")
            print("3. User login")
            print("0. Exit program")
            choice = input("Your choice: ").strip()

            if choice == "1":
                self.admin_login()
            elif choice == "2":
                self.register()
            elif choice == "3":
                self.login()
            elif choice == "0":
                self.save_all()
                print("Thank you for visiting Novin Shop.")
                break
            else:
                print("Invalid option.")


if __name__ == "__main__":
    try:
        Shop().run()
    except (KeyboardInterrupt, EOFError):
        print("\nProgram stopped.")
