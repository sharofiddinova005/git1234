from datetime import datetime
from sqlalchemy import create_engine, Column, Integer, String, ForeignKey, Boolean
from sqlalchemy.orm import sessionmaker, relationship, declarative_base

Base = declarative_base()

# ----------------- MODELLAR -----------------

class User(Base):
    __tablename__ = "users"
    id = Column(Integer, primary_key=True)
    username = Column(String(100), unique=True)
    password = Column(String(100))
    is_admin = Column(Boolean, default=False)
    balance = Column(Integer, default=0)

    cart = relationship("Cart", back_populates="user", cascade="all, delete-orphan")

    def __repr__(self):
        return f"{self.username} (Admin)" if self.is_admin else f"{self.username}"


class Product(Base):
    __tablename__ = "products"
    id = Column(Integer, primary_key=True)
    title = Column(String(200))
    price = Column(Integer)
    stock = Column(Integer)  # Ombordagi mavjud miqdor

    def __repr__(self):
        return f"{self.id}. {self.title} — {self.price} so'm | Ombor: {self.stock} kg"


class Cart(Base):
    __tablename__ = "cart"
    id = Column(Integer, primary_key=True)
    quantity = Column(Integer)

    user_id = Column(Integer, ForeignKey("users.id"))
    product_id = Column(Integer, ForeignKey("products.id"))

    user = relationship("User", back_populates="cart")
    product = relationship("Product")

    def __repr__(self):
        return f"{self.product.title} — {self.quantity} kg"


# ----------------- BAZA -----------------
engine = create_engine("sqlite:///shop.db", echo=False, connect_args={"check_same_thread": False})
Base.metadata.create_all(engine)
Session = sessionmaker(bind=engine)
session = Session()

# ----------------- ADMIN YO‘Q BO‘LSA YARATISH -----------------
def create_default_admin():
    admin = session.query(User).filter_by(username="admin").first()
    if not admin:
        admin = User(username="admin", password="admin123", is_admin=True, balance=0)
        session.add(admin)
        session.commit()
create_default_admin()


# ----------------- REGISTRATSIYA -----------------
def register():
    print("\n--- RO'YXATDAN O'TISH ---")
    username = input("Username: ")
    if username.lower() == "admin":
        print("Admin ro'yxatdan o'tolmaydi!")
        return
    password = input("Parol: ")

    if session.query(User).filter_by(username=username).first():
        print("Bunday username mavjud!")
        return

    new_user = User(username=username, password=password)
    session.add(new_user)
    session.commit()
    print("Muvaffaqiyatli ro‘yxatdan o‘tdingiz!")


# ----------------- LOGIN -----------------
def login():
    print("\n--- LOGIN ---")
    username = input("Login: ")
    password = input("Parol: ")

    user = session.query(User).filter_by(username=username).first()

    if not user:
        print("Bunday login yo‘q!")
        return None

    if user.password != password:
        print("Parol xato!")
        return None

    print(f"Tizimga xush kelibsiz, {user.username}!")
    return user


# ----------------- ADMIN PANEL -----------------
def admin_menu(user):
    while True:
        print("""
--- ADMIN MENYU ---
1. Mahsulot qo‘shish
2. Mahsulotlarni ko‘rish
3. Mahsulot tahrirlash
4. Ombor miqdorini o‘zgartirish
5. Foydalanuvchi savatlarini ko‘rish
6. Chiqish
""")
        c = input("Tanlang: ")

        if c == "1":
            add_product()
        elif c == "2":
            show_products()
        elif c == "3":
            edit_product()
        elif c == "4":
            change_stock()
        elif c == "5":
            show_all_carts()
        elif c == "6":
            break


# ----------------- ADMIN FUNKSIYALARI -----------------
def add_product():
    title = input("Mahsulot nomi: ")
    price = int(input("Narxi: "))
    stock = int(input("Miqdori (kg): "))
    p = Product(title=title, price=price, stock=stock)
    session.add(p)
    session.commit()
    print("Mahsulot qo‘shildi!")


def show_products():
    products = session.query(Product).all()
    if not products:
        print("Hali mahsulot yo‘q!")
    for p in products:
        print(p)


def edit_product():
    show_products()
    pid = int(input("Tahrirlash ID: "))
    product = session.get(Product, pid)
    if not product:
        print("Topilmadi!")
        return
    product.title = input("Yangi nom: ")
    product.price = int(input("Yangi narx: "))
    session.commit()
    print("Yangilandi!")


def change_stock():
    show_products()
    pid = int(input("Ombor ID: "))
    product = session.get(Product, pid)
    if not product:
        print("Topilmadi!")
        return
    product.stock = int(input("Yangi ombor miqdori: "))
    session.commit()
    print("Ombor yangilandi!")


def show_all_carts():
    users = session.query(User).filter_by(is_admin=False).all()
    for u in users:
        print(f"\n{u.username} savati:")
        for item in u.cart:
            print(f"  {item}")


# ----------------- USER FUNKSIYALARI -----------------
def user_menu(user):
    while True:
        print(f"""
--- USER MENYU ---
Balans: {user.balance} so‘m

1. Mahsulotlarni ko‘rish
2. Savatga qo‘shish
3. Savatni ko‘rish
4. Sotib olish
5. Balansni to‘ldirish
6. Chiqish
""")
        c = input("Tanlang: ")
        if c == "1":
            show_products()
        elif c == "2":
            add_to_cart(user)
        elif c == "3":
            show_cart(user)
        elif c == "4":
            buy_products(user)
        elif c == "5":
            add_balance(user)
        elif c == "6":
            break


def add_to_cart(user):
    show_products()
    pid = int(input("Mahsulot ID: "))
    product = session.get(Product, pid)
    if not product:
        print("Topilmadi!")
        return
    if product.stock <= 0:
        print("Kechirasiz, mahsulot tugadi!")
        return

    qty = int(input("Necha kg: "))
    if qty > product.stock:
        print("Omborda yetarli miqdor yo‘q!")
        return

    cart_item = session.query(Cart).filter_by(user_id=user.id, product_id=product.id).first()
    if cart_item:
        cart_item.quantity += qty
    else:
        cart_item = Cart(user_id=user.id, product_id=product.id, quantity=qty)
        session.add(cart_item)

    session.commit()
    print("Savatga qo‘shildi!")


def show_cart(user):
    print("\n--- SAVAT ---")
    if not user.cart:
        print("Savat bo‘sh!")
    for item in user.cart:
        print(f"{item.product.title} — {item.quantity} kg")


def buy_products(user):
    if not user.cart:
        print("Savat bo‘sh!")
        return

    total = sum(item.product.price * item.quantity for item in user.cart)
    print(f"Umumiy narx: {total} so‘m")

    if user.balance < total:
        print("Balans yetarli emas!")
        return

    for item in user.cart:
        if item.quantity > item.product.stock:
            print(f"{item.product.title} tugagan!")
            return

    user.balance -= total

    for item in user.cart:
        item.product.stock -= item.quantity
        session.delete(item)

    session.commit()
    print("Xarid bajarildi!")


def add_balance(user):
    amount = int(input("Qancha pul qo‘shmoqchisiz: "))
    user.balance += amount
    session.commit()
    print("Balans to‘ldirildi!")


# ----------------- MAIN -----------------
def main():
    while True:
        print("""
1. Login
2. Ro'yxatdan o'tish
3. Chiqish
""")
        c = input("Tanlang: ")
        if c == "1":
            user = login()
            if user:
                if user.is_admin:
                    admin_menu(user)
                else:
                    user_menu(user)
        elif c == "2":
            register()
        elif c == "3":
            break


if __name__ == "__main__":
    main()
