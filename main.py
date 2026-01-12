
from fastapi import FastAPI    # fastapi-> module/library, FastAPI-> class
from models import Product
from fastapi.middleware.cors import CORSMiddleware

app = FastAPI()    # create FastAPI instance(object of FastAPI class)

app.add_middleware( 
    CORSMiddleware,
    allow_origins=["http://localhost:3000"],  # allow_origins=["*"] --> Allow all origins
    allow_methods=["*"]
)

@app.get("/")    # decorator
def greet():
    return "Welcome to Telusko Trac - (https://www.youtube.com/watch?v=Fmw1i1cBYq4&list=PLsyeobzWxl7qF4ASwCZZDXor_Y0YJ3Qfc&index=3)"


products = [
    Product(id=1, name="Laptop", description="A high-performance laptop", price=999.99, quantity=10),
    Product(id=2, name="Smartphone", description="A latest model smartphone", price=699.99, quantity=25),
    Product(id=3, name="Tablet", description="A lightweight tablet", price=399.99, quantity=15),
    Product(id=4, name="Smartwatch", description="A stylish smartwatch", price=249.99, quantity=30),
    Product(id=6, name="Headphones", description="Noise-cancelling headphones", price=199.99, quantity=50)
]

@app.get("/product")
def get_products():
    return {"products": products} 

@app.get("/product/{id}")
def get_product_by_id(id: int):
    for product in products:
        if product.id == id:
            return product
    return "Product not found"

@app.post("/product")
def add_product(product: Product):
    products.append(product)
    return {"message": "Product added successfully", "product": product}    

@app.put("/product")
def update_product(id: int, updated_product: Product):
    for i in range(len(products)): # range(3) -> 0,1,2
        if products[i].id == id:
            products[i] = updated_product
            return {"message": "Product updated successfully", "product": updated_product}
    return "Product not found"

@app.delete("/product/{id}")
def delete_product(id: int):
    for i in range(len(products)):
        if products[i].id == id:
           del products[i]
           return {"message": "Product deleted successfully"}
    return "Product not found"

# Database:

from database import session, engine
import database_models
from sqlalchemy.orm import Session
from fastapi import Depends

database_models.Base.metadata.create_all(bind=engine)   #Create tables in the database. 

def get_db():
    db = session()
    try:
        yield db    # provide the database session to the caller
    finally:
        db.close()

def init_db():      
    db = session()    # Code to initialize the database, create tables, etc.
    count = db.query(database_models.Product).count()   # Check if table is empty
    if count == 0:    # if table is empty populate eith dummy data, if you have any data, just don't do it.
        for product in products:
            db.add(database_models.Product(**product.model_dump()))  # model_dump()-> Pydantic method to convert Pydantic model to dictionary.
        db.commit()   # spara i DB

init_db()    

@app.get("/products")
def get_all_products(db: Session = Depends(get_db)):    # Dependency Injection
    db_products = db.query(database_models.Product).all()  # get all products from the database
    return db_products

@app.get("/products/{id}")
def get_product_by_id(id: int, db: Session = Depends(get_db)):
    db_product = db.query(database_models.Product).filter(database_models.Product.id == id).first()
    if db_product:
        return db_product
    return "Product not found"

@app.post("/products")
def add_product(db_product: Product, db: Session = Depends(get_db)):
    db.add(database_models.Product(**db_product.model_dump()))
    db.commit()
    return {"message": "Product added successfully", "product": db_product}    

@app.put("/products/{id}")
def update_product(id: int, db_product: Product, db: Session = Depends(get_db)):
    updated_product = db.query(database_models.Product).filter(database_models.Product.id == id).first()
    if updated_product:
        updated_product.name = db_product.name
        updated_product.description = db_product.description
        updated_product.price = db_product.price
        updated_product.quantity = db_product.quantity
        db.commit()
        return "Product updated successfully"
    return "Product not found"

@app.delete("/products/{id}")
def delete_product(id: int, db: Session = Depends(get_db)):
    db_product = db.query(database_models.Product).filter(database_models.Product.id == id).first()
    if db_product:
        db.delete(db_product)
        db.commit()
        return "Product deleted successfully"
    else:
        return "Product not found"