from datetime import datetime
from sqlalchemy import Column, Integer, String, Float, Boolean, DateTime, ForeignKey, Text
from sqlalchemy.orm import relationship
from database import Base


class Category(Base):
    __tablename__ = "categories"
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(60), unique=True, nullable=False)
    dishes = relationship("Dish", back_populates="category")


class Dish(Base):
    __tablename__ = "dishes"
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(120), nullable=False)
    description = Column(Text, default="")
    price = Column(Float, nullable=False, default=0)
    tag = Column(String(40), default="")
    image_url = Column(String(400), default="")
    available = Column(Boolean, default=True)
    category_id = Column(Integer, ForeignKey("categories.id"))
    category = relationship("Category", back_populates="dishes")


class Table(Base):
    __tablename__ = "tables"
    id = Column(Integer, primary_key=True, index=True)
    number = Column(String(4), unique=True, nullable=False)
    seats = Column(Integer, default=4)
    status = Column(String(12), default="free")  # free | busy | booked


class Reservation(Base):
    __tablename__ = "reservations"
    id = Column(Integer, primary_key=True, index=True)
    ref = Column(String(20), unique=True)
    date = Column(String(10))        # YYYY-MM-DD
    time = Column(String(5))         # HH:MM
    people = Column(Integer, default=2)
    service = Column(String(20), default="diner")
    name = Column(String(120))
    phone = Column(String(40))
    email = Column(String(120), default="")
    notes = Column(String(300), default="")
    status = Column(String(20), default="confirmee")  # confirmee | en_attente | annulee
    deposit_amount = Column(Float, default=0)
    deposit_method = Column(String(30), default="")
    created_at = Column(DateTime, default=datetime.now)


class Order(Base):
    __tablename__ = "orders"
    id = Column(Integer, primary_key=True, index=True)
    ref = Column(String(20), unique=True)
    created_at = Column(DateTime, default=datetime.now)
    channel = Column(String(30), default="En ligne")
    mode = Column(String(20), default="Sur place")  # Sur place | À emporter | Livraison
    table_number = Column(String(4), nullable=True)
    customer = Column(String(120), default="Client")
    phone = Column(String(40), default="")
    subtotal = Column(Float, default=0)
    delivery_fee = Column(Float, default=0)
    total = Column(Float, default=0)
    status = Column(String(20), default="en_attente")  # en_attente | en_cuisine | prete | servie | livree | annulee
    payment_method = Column(String(30), default="Espèces")
    paid = Column(Boolean, default=False)
    invoice = Column(String(40), nullable=True)
    driver = Column(String(80), nullable=True)
    items = relationship("OrderItem", back_populates="order", cascade="all, delete-orphan")


class OrderItem(Base):
    __tablename__ = "order_items"
    id = Column(Integer, primary_key=True, index=True)
    order_id = Column(Integer, ForeignKey("orders.id"))
    dish_id = Column(Integer, nullable=True)
    name = Column(String(120))
    price = Column(Float, default=0)
    qty = Column(Integer, default=1)
    order = relationship("Order", back_populates="items")


class StockItem(Base):
    __tablename__ = "stock_items"
    id = Column(Integer, primary_key=True, index=True)
    ingredient = Column(String(120), nullable=False)
    qty = Column(Float, default=0)
    unit = Column(String(10), default="kg")
    min_qty = Column(Float, default=0)
    status = Column(String(20), default="normal")  # normal | bas | critique | attente


class Client(Base):
    __tablename__ = "clients"
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(120))
    phone = Column(String(40), default="")
    orders_count = Column(Integer, default=0)
    points = Column(Integer, default=0)
    last_visit = Column(String(10), default="")

class User(Base):
    __tablename__ = "users"
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(120), nullable=False)
    email = Column(String(160), unique=True, nullable=False)
    password_hash = Column(String(200), nullable=False)
    role = Column(String(20), default="user", nullable=False)   # "user" | "admin"
    created_at = Column(DateTime, default=datetime.now)