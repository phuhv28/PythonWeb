from sqlalchemy.orm import Session
from sqlalchemy import func
from . import models, schemas
from typing import List, Optional

def get_customers(db: Session, skip: int = 0, limit: int = 100, search: Optional[str] = None):
    query = db.query(models.Customer)
    if search:
        query = query.filter(models.Customer.customerName.contains(search))
    return query.offset(skip).limit(limit).all()

def get_customer(db: Session, customer_number: int):
    return db.query(models.Customer).filter(models.Customer.customerNumber == customer_number).first()

def get_orders(db: Session, skip: int = 0, limit: int = 100, customer_number: Optional[int] = None):
    query = db.query(models.Order)
    if customer_number:
        query = query.filter(models.Order.customerNumber == customer_number)
    orders = query.offset(skip).limit(limit).all()
    print(f"Orders fetched: {len(orders)}")
    return orders

def get_order(db: Session, order_number: int):
    return db.query(models.Order).filter(models.Order.orderNumber == order_number).first()

def get_sales_stats(db: Session):
    total_sales = db.query(func.sum(models.OrderDetail.priceEach * models.OrderDetail.quantityOrdered)).join(models.Order).scalar() or 0
    total_orders = db.query(models.Order).count()
    total_customers = db.query(models.Customer).count()
    return {"total_sales": total_sales, "total_orders": total_orders, "total_customers": total_customers}

def get_sales_by_customer(db: Session):
    result = db.query(
        models.Customer.customerName,
        func.sum(models.OrderDetail.priceEach * models.OrderDetail.quantityOrdered).label('total_sales')
    ).select_from(models.Customer).join(models.Order).join(models.OrderDetail).group_by(models.Customer.customerNumber).order_by(func.sum(models.OrderDetail.priceEach * models.OrderDetail.quantityOrdered).desc()).limit(10).all()
    print(f"Sales by customer: {result}")
    return result

def get_orders_by_status(db: Session):
    from sqlalchemy import func
    result = db.query(
        models.Order.status,
        func.count(models.Order.orderNumber).label('count')
    ).group_by(models.Order.status).all()
    return result

def get_pivot_sales(db: Session):
    result = db.query(
        models.ProductLine.productLine,
        models.Customer.customerName,
        func.sum(models.OrderDetail.priceEach * models.OrderDetail.quantityOrdered).label('total_sales')
    ).select_from(models.ProductLine).join(models.Product).join(models.OrderDetail).join(models.Order).join(models.Customer).group_by(models.ProductLine.productLine, models.Customer.customerNumber).all()
    return result