from datetime import datetime
from sqlalchemy import create_engine, Column, Integer, String, Text, ForeignKey, DateTime
from sqlalchemy.orm import relationship, sessionmaker, declarative_base

Base = declarative_base()

# ------------------ MODELLAR ------------------
class Category(Base):
    __tablename__ = "category"
    id = Column(Integer, primary_key=True)
    title = Column(String(100), nullable=False)
    create_ed = Column(DateTime, default=datetime.now)
    update_ed = Column(DateTime, default=datetime.now, onupdate=datetime.now)

    # Aloqa (relationship)
    news = relationship("News", back_populates="category", cascade="all, delete")

    def __repr__(self):
        return f"{self.id}. {self.title}"


class News(Base):
    __tablename__ = "news"
    id = Column(Integer, primary_key=True)
    title = Column(String(200), nullable=False)
    content = Column(Text, nullable=False)
    create_ed = Column(DateTime, default=datetime.now)
    update_ed = Column(DateTime, default=datetime.now, onupdate=datetime.now)

    category_id = Column(Integer, ForeignKey("category.id"))
    category = relationship("Category", back_populates="news")

    def __repr__(self):
        return f"{self.id}. {self.title} (Category: {self.category.title})"


# -- BAZA O‘RNATISH ---
engine = create_engine("sqlite:///news.db")
Base.metadata.create_all(engine)
Session = sessionmaker(bind=engine)
session = Session()


# --- FUNKSIYALAR ---

# CATEGORY CRUD
def create_category():
    title = input("Kategoriya nomi: ")
    new_cat = Category(title=title)
    session.add(new_cat)
    session.commit()
    print(" Kategoriya qo‘shildi!")


def update_category():
    show_categories()
    cat_id = int(input("O‘zgartirmoqchi bo‘lgan ID: "))
    cat = session.get(Category, cat_id)
    if cat:
        new_title = input("Yangi nom: ")
        cat.title = new_title
        session.commit()
        print(" Kategoriya yangilandi!")
    else:
        print(" Bunday ID topilmadi!")


def delete_category():
    show_categories()
    cat_id = int(input("O‘chirmoqchi bo‘lgan ID: "))
    cat = session.get(Category, cat_id)
    if cat:
        session.delete(cat)
        session.commit()
        print(" Kategoriya va unga bog‘liq barcha yangiliklar o‘chirildi!")
    else:
        print(" Bunday ID topilmadi!")


def show_categories():
    cats = session.query(Category).all()
    if cats:
        for c in cats:
            print(c)
    else:
        print(" Hali kategoriya yo‘q!")


# NEWS CRUD
def create_news():
    show_categories()
    cat_id = int(input("Kategoriya ID: "))
    title = input("News sarlavhasi: ")
    content = input("Matni: ")

    cat = session.get(Category, cat_id)
    if cat:
        new_news = News(title=title, content=content, category=cat)
        session.add(new_news)
        session.commit()
        print(" News qo‘shildi!")
    else:
        print(" Kategoriya topilmadi!")


def update_news():
    show_news()
    n_id = int(input("Yangilamoqchi bo‘lgan news ID: "))
    news = session.get(News, n_id)
    if news:
        news.title = input("Yangi sarlavha: ")
        news.content = input("Yangi matn: ")
        session.commit()
        print(" News yangilandi!")
    else:
        print(" Bunday ID topilmadi!")


def delete_news():
    show_news()
    n_id = int(input("O‘chirmoqchi bo‘lgan news ID: "))
    news = session.get(News, n_id)
    if news:
        session.delete(news)
        session.commit()
        print(" News o‘chirildi!")
    else:
        print(" Bunday ID topilmadi!")


def show_news():
    news_list = session.query(News).all()
    if news_list:
        for n in news_list:
            print(f"{n.id}. {n.title} | {n.category.title} | {n.create_ed.strftime('%Y-%m-%d %H:%M')}")
    else:
        print(" Hali yangilik yo‘q!")


# ---MENYU ---
def main_menu():
    while True:
        print("""
======== ASOSIY MENYU ========
1. Category CRUD
2. News CRUD
3. Chiqish
""")
        choice = input("Tanlang: ")

        if choice == "1":
            category_menu()
        elif choice == "2":
            news_menu()
        elif choice == "3":
            print("Dastur tugadi ")
            break
        else:
            print("Noto‘g‘ri tanlov!")


def category_menu():
    while True:
        print("""
--- CATEGORY CRUD ---
1. Qo‘shish
2. O‘zgartirish
3. Ko‘rish
4. O‘chirish
5. Orqaga
""")
        c = input("Tanlang: ")
        if c == "1":
            create_category()
        elif c == "2":
            update_category()
        elif c == "3":
            show_categories()
        elif c == "4":
            delete_category()
        elif c == "5":
            break
        else:
            print("Noto‘g‘ri tanlov!")


def news_menu():
    while True:
        print("""
--- NEWS CRUD ---
1. Qo‘shish
2. O‘zgartirish
3. Ko‘rish
4. O‘chirish
5. Orqaga
""")
        c = input("Tanlang: ")
        if c == "1":
            create_news()
        elif c == "2":
            update_news()
        elif c == "3":
            show_news()
        elif c == "4":
            delete_news()
        elif c == "5":
            break
        else:
            print("Noto‘g‘ri tanlov!")


if __name__ == "__main__":
    main_menu()



