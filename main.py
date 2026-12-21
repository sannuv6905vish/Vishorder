from fastapi import FastAPI, Depends, HTTPException
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
from sqlalchemy.orm import Session
from pydantic import BaseModel, HttpUrl, Field
from app.db import Base, engine, get_db
from app.models import Account, Product, SavedCart, SavedAddress, OrderRecord
from app.auth import current_admin

Base.metadata.create_all(bind=engine)
app = FastAPI(title="Myntra Bulk Manager", version="0.1.0")

class AccountIn(BaseModel):
    label: str = Field(min_length=1, max_length=80)
    phone_last4: str = Field(default="", pattern=r"^$|^\d{4}$")

class ProductIn(BaseModel):
    url: HttpUrl
    title: str = ""
    notes: str = ""

class CartIn(BaseModel):
    name: str
    account_id: int
    product_url: HttpUrl
    notes: str = ""

class AddressIn(BaseModel):
    name: str
    account_id: int
    provider_reference: str = ""

class OrderIn(BaseModel):
    account_id: int
    product_url: HttpUrl
    payment_preference: str = "COD"
    notes: str = ""

@app.get("/api/health")
def health():
    return {"ok": True, "service": "Myntra Bulk Manager"}

@app.get("/api/me")
def me(user=Depends(current_admin)):
    return {"id": user.get("id"), "name": user.get("first_name", "Admin")}

@app.get("/api/accounts")
def list_accounts(db: Session = Depends(get_db), _=Depends(current_admin)):
    return db.query(Account).order_by(Account.id.desc()).all()

@app.post("/api/accounts")
def add_account(payload: AccountIn, db: Session = Depends(get_db), _=Depends(current_admin)):
    row = Account(**payload.model_dump())
    db.add(row); db.commit(); db.refresh(row)
    return row

@app.patch("/api/accounts/{account_id}")
def update_account(account_id: int, status: str, db: Session = Depends(get_db), _=Depends(current_admin)):
    row = db.get(Account, account_id)
    if not row: raise HTTPException(404, "Account not found")
    if status not in {"active", "paused", "archived"}: raise HTTPException(400, "Invalid status")
    row.status = status; db.commit(); return row

@app.get("/api/products")
def list_products(db: Session = Depends(get_db), _=Depends(current_admin)):
    return db.query(Product).order_by(Product.id.desc()).all()

@app.post("/api/products")
def add_product(payload: ProductIn, db: Session = Depends(get_db), _=Depends(current_admin)):
    url = str(payload.url)
    if "myntra.com" not in url.lower():
        raise HTTPException(400, "Only Myntra product URLs are accepted")
    if db.query(Product).filter_by(url=url).first():
        raise HTTPException(409, "Product URL already exists")
    row = Product(url=url, title=payload.title, notes=payload.notes)
    db.add(row); db.commit(); db.refresh(row); return row

@app.get("/api/carts")
def list_carts(db: Session = Depends(get_db), _=Depends(current_admin)):
    return db.query(SavedCart).all()

@app.post("/api/carts")
def add_cart(payload: CartIn, db: Session = Depends(get_db), _=Depends(current_admin)):
    if not db.get(Account, payload.account_id): raise HTTPException(404, "Account not found")
    row = SavedCart(name=payload.name, account_id=payload.account_id,
                    product_url=str(payload.product_url), notes=payload.notes)
    db.add(row); db.commit(); db.refresh(row); return row

@app.get("/api/addresses")
def list_addresses(db: Session = Depends(get_db), _=Depends(current_admin)):
    return db.query(SavedAddress).all()

@app.post("/api/addresses")
def add_address(payload: AddressIn, db: Session = Depends(get_db), _=Depends(current_admin)):
    if not db.get(Account, payload.account_id): raise HTTPException(404, "Account not found")
    row = SavedAddress(**payload.model_dump())
    db.add(row); db.commit(); db.refresh(row); return row

@app.get("/api/orders")
def list_orders(db: Session = Depends(get_db), _=Depends(current_admin)):
    return db.query(OrderRecord).order_by(OrderRecord.id.desc()).all()

@app.post("/api/orders")
def create_order_record(payload: OrderIn, db: Session = Depends(get_db), _=Depends(current_admin)):
    if not db.get(Account, payload.account_id): raise HTTPException(404, "Account not found")
    if "myntra.com" not in str(payload.product_url).lower():
        raise HTTPException(400, "Only Myntra product URLs are accepted")
    if payload.payment_preference not in {"COD", "UPI"}:
        raise HTTPException(400, "Payment preference must be COD or UPI")
    # Creates a tracking record only. It does not place an order or initiate payment.
    row = OrderRecord(account_id=payload.account_id, product_url=str(payload.product_url),
                      payment_preference=payload.payment_preference, notes=payload.notes)
    db.add(row); db.commit(); db.refresh(row); return row

@app.patch("/api/orders/{order_id}")
def update_order(order_id: int, status: str, external_order_ref: str = "",
                 db: Session = Depends(get_db), _=Depends(current_admin)):
    allowed = {"draft", "submitted_by_user", "confirmed", "shipped", "delivered", "cancelled", "failed"}
    if status not in allowed: raise HTTPException(400, "Invalid order status")
    row = db.get(OrderRecord, order_id)
    if not row: raise HTTPException(404, "Order not found")
    row.status = status
    row.external_order_ref = external_order_ref
    db.commit(); return row

@app.get("/")
def index():
    return FileResponse("app/static/index.html")

app.mount("/static", StaticFiles(directory="app/static"), name="static")
