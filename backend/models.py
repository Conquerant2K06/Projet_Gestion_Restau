from sqlalchemy import Column, Integer, String, Float, ForeignKey
from sqlalchemy.orm import relationship
from database import Base

class Product(Base):
    __tablename__ = "products"
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, index=True)
    price = Column(Float)
    category = Column(String)
    emoji = Column(String)
    desc = Column(String)
    image_url = Column(String, nullable=True) # <-- NOUVEAU

class Table(Base):
    __tablename__ = "tables"
    id = Column(Integer, primary_key=True, index=True)
    num = Column(String)
    zone = Column(String)
    couverts = Column(Integer)
    status = Column(String, default="libre")
    info = Column(String, default="Libre")

class Order(Base):
    __tablename__ = "orders"
    id = Column(Integer, primary_key=True, index=True)
    total = Column(Float)
    status = Column(String, default="OUVERTE")
    items = relationship("OrderItem", back_populates="order")

class OrderItem(Base):
    __tablename__ = "order_items"
    id = Column(Integer, primary_key=True, index=True)
    order_id = Column(Integer, ForeignKey("orders.id"))
    product_id = Column(Integer, ForeignKey("products.id"))
    quantity = Column(Integer)
    note = Column(String, nullable=True)
    order = relationship("Order", back_populates="items")
    product = relationship("Product")

# NOUVEAU : Modèle Utilisateur
class User(Base):
    __tablename__ = "users"
    id = Column(Integer, primary_key=True, index=True)
    nom = Column(String)
    prenom = Column(String)
    email = Column(String, unique=True, index=True)
    password = Column(String) # En vrai, on hashe le mot de passe !
    role = Column(String, default="client") # 'client' ou 'admin'