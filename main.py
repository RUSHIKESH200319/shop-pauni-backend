from fastapi import FastAPI, Depends, HTTPException
from sqlalchemy.orm import Session

from database import engine, SessionLocal, Base
from models import User, Product
from schemas import UserCreate, Login, ProductCreate
from auth import hash_password, verify_password

app = FastAPI(title="Shop Pauni API")

Base.metadata.create_all(bind=engine)

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

@app.get("/")
def home():
    return {"message": "Shop Pauni Backend with DB Running"}

@app.post("/register")
def register(user: UserCreate, db: Session = Depends(get_db)):
    if db.query(User).filter(User.email == user.email).first():
        raise HTTPException(status_code=400, detail="Email already registered")

    new_user = User(
        name=user.name,
        email=user.email,
        password=hash_password(user.password)
    )
    db.add(new_user)
    db.commit()
    return {"message": "User registered successfully"}

@app.post("/login")
def login(data: Login, db: Session = Depends(get_db)):
    user = db.query(User).filter(User.email == data.email).first()
    if not user or not verify_password(data.password, user.password):
        raise HTTPException(status_code=401, detail="Invalid credentials")

    return {"message": "Login successful", "user_id": user.id}

@app.post("/product")
def add_product(product: ProductCreate, db: Session = Depends(get_db)):
    new_product = Product(
        title=product.title,
        price=product.price
    )
    db.add(new_product)
    db.commit()
    return {"message": "Product added"}

@app.get("/products")
def get_products(db: Session = Depends(get_db)):
    return db.query(Product).all()
