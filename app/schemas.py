from pydantic import BaseModel
from typing import Optional, List
from datetime import date

class CustomerBase(BaseModel):
    customerName: str
    contactLastName: str
    contactFirstName: str
    phone: str
    addressLine1: str
    addressLine2: Optional[str] = None
    city: str
    state: Optional[str] = None
    postalCode: Optional[str] = None
    country: str
    salesRepEmployeeNumber: Optional[int] = None
    creditLimit: Optional[float] = None

class CustomerCreate(CustomerBase):
    pass

class Customer(CustomerBase):
    customerNumber: int

    class Config:
        from_attributes = True

class OrderBase(BaseModel):
    orderDate: date
    requiredDate: date
    shippedDate: Optional[date] = None
    status: str
    comments: Optional[str] = None
    customerNumber: int

class OrderCreate(OrderBase):
    pass

class Order(OrderBase):
    orderNumber: int
    customer: Optional[Customer] = None

    class Config:
        from_attributes = True

class OrderDetailBase(BaseModel):
    productCode: str
    quantityOrdered: int
    priceEach: float
    orderLineNumber: int

class OrderDetailCreate(OrderDetailBase):
    pass

class OrderDetail(OrderDetailBase):
    orderNumber: int

    class Config:
        from_attributes = True

class ProductBase(BaseModel):
    productName: str
    productLine: str
    productScale: str
    productVendor: str
    productDescription: str
    quantityInStock: int
    buyPrice: float
    MSRP: float

class ProductCreate(ProductBase):
    pass

class Product(ProductBase):
    productCode: str

    class Config:
        from_attributes = True

class SalesStats(BaseModel):
    total_sales: float
    total_orders: int
    total_customers: int