from fastapi import FastAPI, HTTPException, Depends
from sqlalchemy.orm import Session
from pydantic_schemas import Product as PydanticSchema
from db_config import SessionLocal
from db_config import engine
import db_models

app = FastAPI()

db_models.Base.metadata.create_all(bind=engine)

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

@app.get("/products")
async def get_products(db: Session = Depends(get_db)):
    return db.query(db_models.Product).all()

@app.get("/products/{id}")
async def get_product(id: int, db: Session = Depends(get_db)):
    db_product = db.query(db_models.Product).filter(db_models.Product.id == id).first()

    if db_product is None:
        raise HTTPException(
            status_code=404, detail="Product not found"
        )

    return db_product

@app.post("/products")
async def create_product(product: PydanticSchema, db: Session = Depends(get_db)):
    new_product = db_models.Product(**product.model_dump())
    db.add(new_product)
    db.commit()
    return new_product

@app.put("/products/{id}")
async def update_product(id: int, product: PydanticSchema, db: Session = Depends(get_db)):
    db_product = db.query(db_models.Product).filter(db_models.Product.id == id).first()

    if db_product is None:
        raise HTTPException(
            status_code=404, detail="Product not found"
        )

    db_product.name = product.name
    db_product.description = product.description
    db_product.price = product.price
    db_product.quantity = product.quantity
    db.commit()
    return db_product

@app.delete("/products/{id}")
async def delete_product(id: int, db: Session = Depends(get_db)):
    db_product = db.query(db_models.Product).filter(db_models.Product.id == id).first()

    if db_product is None:
        raise HTTPException(
            status_code=404, detail="Product not found"
        )


    db.delete(db_product)

    db.commit()

