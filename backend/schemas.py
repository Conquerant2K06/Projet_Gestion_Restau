from typing import List, Optional
from datetime import datetime
from pydantic import BaseModel


class CategoryOut(BaseModel):
    id: int
    name: str

    class Config:
        from_attributes = True


class DishBase(BaseModel):
    name: str
    description: str = ""
    price: float = 0
    tag: str = ""
    image_url: str = ""
    available: bool = True
    category_id: Optional[int] = None


class DishIn(DishBase):
    pass


class DishOut(DishBase):
    id: int
    category: Optional[CategoryOut] = None

    class Config:
        from_attributes = True


class TableOut(BaseModel):
    id: int
    number: str
    seats: int
    status: str

    class Config:
        from_attributes = True


class TableStatusIn(BaseModel):
    status: str


class ReservationIn(BaseModel):
    date: str
    time: str
    people: int = 2
    service: str = "diner"
    name: str
    phone: str
    email: str = ""
    notes: str = ""


class ReservationOut(BaseModel):
    id: int
    ref: str
    date: str
    time: str
    people: int
    service: str
    name: str
    phone: str
    email: str
    notes: str
    status: str
    deposit_amount: float
    deposit_method: str

    class Config:
        from_attributes = True


class ReservationStatusIn(BaseModel):
    status: str


class OrderItemIn(BaseModel):
    dish_id: int
    qty: int = 1


class OrderItemOut(BaseModel):
    id: int
    dish_id: Optional[int]
    name: str
    price: float
    qty: int

    class Config:
        from_attributes = True


class OrderIn(BaseModel):
    mode: str = "Sur place"
    table_number: Optional[str] = None
    customer: str = "Client"
    phone: str = ""
    payment_method: str = "Espèces"
    channel: str = "En ligne"
    items: List[OrderItemIn]


class OrderOut(BaseModel):
    id: int
    ref: str
    created_at: datetime
    channel: str
    mode: str
    table_number: Optional[str]
    customer: str
    phone: str
    subtotal: float
    delivery_fee: float
    total: float
    status: str
    payment_method: str
    paid: bool
    invoice: Optional[str]
    driver: Optional[str]
    items: List[OrderItemOut] = []

    class Config:
        from_attributes = True


class OrderStatusIn(BaseModel):
    status: str


class DriverIn(BaseModel):
    driver: str


class StockOut(BaseModel):
    id: int
    ingredient: str
    qty: float
    unit: str
    min_qty: float
    status: str

    class Config:
        from_attributes = True


class StockEntryIn(BaseModel):
    qty: float


class ClientOut(BaseModel):
    id: int
    name: str
    phone: str
    orders_count: int
    points: int
    last_visit: str

    class Config:
        from_attributes = True

class AuthRegisterIn(BaseModel):
    name: str
    email: str
    password: str


class AuthLoginIn(BaseModel):
    email: str
    password: str


class AuthOut(BaseModel):
    id: int
    name: str
    email: str
    role: str = "user"

    class Config:
        from_attributes = True