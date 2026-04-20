# Classic Models Web App

A web application built with FastAPI, SQLAlchemy, and MySQL for the Classic Models database.

## Features

- REST API for customers, orders, and sales statistics
- Search functionality for customers and orders
- Charts for sales by customer and orders by status
- Pivot table for sales by product line and customer

## Setup

1. Install dependencies:
   ```
   pip install -r requirements.txt
   ```

2. Set up the database:
   - Ensure MySQL is running on localhost:3306
   - Create the classicmodels database and import the sample data

3. Update .env with your database credentials

4. Run the app:
   ```
   uvicorn app.main:app --reload
   ```

5. Open http://localhost:8000 in your browser

## API Endpoints

- GET /customers/ - List customers with optional search
- GET /customers/{id} - Get customer details
- GET /orders/ - List orders with optional customer filter
- GET /orders/{id} - Get order details
- GET /stats/ - Get sales statistics
- GET /charts/sales_by_customer - Chart data
- GET /charts/orders_by_status - Chart data
- GET /pivot/sales - Pivot table data