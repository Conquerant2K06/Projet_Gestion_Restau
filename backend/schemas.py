from pydantic import BaseModel
from typing import List, Optional

class ProductBase(BaseModel):
    name: str
    price: float
    category: str
    emoji: str
    desc: str
    image_url: str | None = None # <-- NOUVEAU
    
class ProductResponse(ProductBase):
    id: int
    class Config:
        from_attributes = True

class TableBase(BaseModel):
    num: str
    zone: str
    couverts: int
    status: str
    info: str

class TableResponse(TableBase):
    id: int
    class Config:
        from_attributes = True

class OrderItemCreate(BaseModel):
    product_id: int
    quantity: int
    note: Optional[str] = ""

class OrderCreate(BaseModel):
    items: List[OrderItemCreate]

class OrderResponse(BaseModel):
    id: int
    total: float
    status: str
    class Config:
        from_attributes = True

# NOUVEAU : Schémas Utilisateur
class UserCreate(BaseModel):
    nom: str
    prenom: str
    email: str
    password: str
    role: Optional[str] = "client"

class UserLogin(BaseModel):
    email: str
    password: str

class UserResponse(BaseModel):
    id: int
    nom: str
    prenom: str
    email: str
    role: str
    class Config:
        from_attributes = True