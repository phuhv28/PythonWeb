import json
import os
import pandas as pd
import plotly.express as px
from google import genai
from typing import Optional, List
from contextlib import asynccontextmanager
from pydantic import BaseModel

from fastapi import FastAPI, Depends, HTTPException, Query, Request
from fastapi.responses import HTMLResponse, JSONResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from sqlalchemy.orm import Session
from dotenv import load_dotenv

# Import các module từ dự án của bạn
from . import crud, models, schemas
from .database import SessionLocal, engine

load_dotenv()

# --- CẤU HÌNH AI CHATBOT (CHUẨN 2026) ---
# Khởi tạo Client theo chuẩn SDK google-genai
GENAI_API_KEY = os.getenv("GENAI_API_KEY")
client = genai.Client(api_key=GENAI_API_KEY)

class ChatRequest(BaseModel):
    message: str

@asynccontextmanager
async def lifespan(app: FastAPI):
    try:
        models.Base.metadata.create_all(bind=engine)
        print("Kết nối Database và khởi tạo bảng thành công.")
    except Exception as e:
        print(f"Lỗi khởi tạo Database: {e}")
    yield

app = FastAPI(lifespan=lifespan, title="Classic Models Dashboard")

app.mount("/static", StaticFiles(directory="static"), name="static")
templates = Jinja2Templates(directory="templates")

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

# --- API CHATBOT AI (CẬP NHẬT LOGIC GỌI AI) ---

@app.post("/chat")
async def ai_assistant(request: ChatRequest, db: Session = Depends(get_db)):
    try:
        stats = crud.get_sales_stats(db)
        context = (
            f"Hệ thống hiện có {stats['total_customers']} khách hàng, "
            f"{stats['total_orders']} đơn hàng với tổng doanh thu {float(stats['total_sales']):,.2f} USD."
        )
        
        prompt = (
            f"Bạn là trợ lý ảo Classic Models. Dữ liệu: {context}. "
            f"Trả lời ngắn gọn câu hỏi bằng tiếng Việt: {request.message}"
        )
        
        # Cấu pháp mới của SDK google-genai
        response = client.models.generate_content(
            model="gemini-3-flash-preview", 
            contents=prompt
        )
        
        return {"response": response.text}
    except Exception as e:
        print(f"Lỗi AI Chat: {e}")
        return {"response": "Xin lỗi, kết nối AI bị gián đoạn. Thử lại sau nhé!"}

# --- API DỮ LIỆU CƠ BẢN ---

@app.get("/customers/", response_model=List[schemas.Customer])
def read_customers(skip: int = 0, limit: int = 100, search: Optional[str] = Query(None), db: Session = Depends(get_db)):
    return crud.get_customers(db, skip=skip, limit=limit, search=search)

@app.get("/orders/", response_model=List[schemas.Order])
def read_orders(skip: int = 0, limit: int = 100, customer_number: Optional[int] = Query(None), db: Session = Depends(get_db)):
    return crud.get_orders(db, skip=skip, limit=limit, customer_number=customer_number)

@app.get("/stats/", response_model=schemas.SalesStats)
def read_sales_stats(db: Session = Depends(get_db)):
    return crud.get_sales_stats(db)

# --- API BIỂU ĐỒ (Đã sửa lỗi 500 bằng JSONResponse) ---

@app.get("/charts/sales_by_customer")
def sales_by_customer_chart(db: Session = Depends(get_db)):
    try:
        data = crud.get_sales_by_customer(db)
        df = pd.DataFrame(data, columns=['customer', 'sales'])
        
        if df.empty:
            return JSONResponse(content={"data": [], "layout": {"title": "Không có dữ liệu"}})

        fig = px.bar(df, x='customer', y='sales', title='Top 10 Doanh số theo Khách hàng')
        fig.update_layout(margin=dict(l=40, r=40, t=60, b=150), xaxis_tickangle=-45)
        
        # Chuyển đổi Figure thành JSON chuẩn để tránh lỗi mã hóa của FastAPI
        chart_dict = json.loads(fig.to_json())
        return JSONResponse(content=chart_dict)
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Lỗi vẽ biểu đồ doanh số: {str(e)}")

@app.get("/charts/orders_by_status")
def orders_by_status_chart(db: Session = Depends(get_db)):
    try:
        data = crud.get_orders_by_status(db)
        df = pd.DataFrame(data, columns=['status', 'count'])
        
        if df.empty:
            return JSONResponse(content={"data": [], "layout": {"title": "Không có dữ liệu"}})

        fig = px.pie(df, values='count', names='status', title='Trạng thái Đơn hàng')
        
        chart_dict = json.loads(fig.to_json())
        return JSONResponse(content=chart_dict)
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Lỗi vẽ biểu đồ trạng thái: {str(e)}")

@app.get("/pivot/sales")
def pivot_sales_data(db: Session = Depends(get_db)):
    try:
        data = crud.get_pivot_sales(db)
        # Ép kiểu float cho doanh số để đảm bảo tính tương thích JSON
        clean_data = [
            {"product_line": row[0], "customer": row[1], "sales": float(row[2])} 
            for row in data
        ]
        df = pd.DataFrame(clean_data)
        if df.empty:
            return {}
        
        pivot = df.pivot_table(values='sales', index='customer', columns='product_line', aggfunc='sum', fill_value=0)
        return pivot.to_dict('index')
    except Exception as e:
        print(f"Lỗi dữ liệu Pivot: {e}")
        return {}


# --- CÁC ROUTE GIAO DIỆN HTML ---

@app.get("/", response_class=HTMLResponse)
def home_page(request: Request):
    return templates.TemplateResponse("index.html", {"request": request, "active_page": "home"})

@app.get("/customers", response_class=HTMLResponse)
def customers_page(request: Request):
    return templates.TemplateResponse("customers.html", {"request": request, "active_page": "customers"})

@app.get("/orders", response_class=HTMLResponse)
def orders_page(request: Request):
    return templates.TemplateResponse("orders.html", {"request": request, "active_page": "orders"})

@app.get("/stats", response_class=HTMLResponse)
def stats_page(request: Request):
    return templates.TemplateResponse("stats.html", {"request": request, "active_page": "stats"})