from fastapi import FastAPI, Form, HTTPException
from pydantic import BaseModel

app = FastAPI()

products = [
    {"id": 1, "name": "키보드", "price": 35000, "stock": 10},
    {"id": 2, "name": "마우스", "price": 20000, "stock": 15},
    {"id": 3, "name": "모니터", "price": 250000, "stock": 5},
    {"id": 4, "name": "책상", "price": 150000, "stock": 3},
    {"id": 5, "name": "의자", "price": 80000, "stock": 8}
]

@app.get("/products")
def read_products(size:int | None=None):
    if size is None:
        return {"count": len(products), "products": products}
    elif size <=0 :
        raise HTTPException(status_code=400, detail="잘못 입력하셨습니다.")
    elif size > len(products):
        return {"count": len(products), "products": products}
    else:
        return {"count": len(products[:size]), "products": products[:size]}

@app.get("/products/{product_id}")
def product_one(product_id: int):
    for product in products:
        if product["id"] == product_id:
            return product

    raise HTTPException(status_code=404, detail="상품을 찾을 수 없습니다.")

class Product(BaseModel):
    name: str
    price: int
    stock: int

@app.post("/products", status_code=201)
def insert_product(product: Product):
    if not product.name.strip():
        raise HTTPException(status_code=400, detail="상품 이름은 공백일 수 없습니다.")
    elif product.price <=0:
        raise HTTPException(status_code=400, detail="가격을 정상적으로 입력하세요.")
    elif product.stock <0:
        raise HTTPException(status_code=400, detail="재고를 정상적으로 입력하세요.")

    for row in products:
        if row["name"]==product.name:
            raise HTTPException(status_code=409, detail="기존 상품과 중복입니다.")

    new_product = {
        "id": len(products) + 1,
        "name": product.name ,
        "price": product.price ,
        "stock": product.stock ,
    }
    products.append(new_product)
    return new_product

@app.post("/orders")
def orders(
    product_id: int = Form() ,
    quantity: int = Form() ,
    customer:str = Form() ,
):

    if quantity < 1:
        raise HTTPException(status_code=400, detail="주문 수량은 1이상이어야 합니다.")
    if not customer.strip():
        raise HTTPException(status_code=400, detail="주문자 이름은 공백만 입력할 수 없습니다.")

    for row in products:
        if row["id"]==product_id:
            if row["stock"] < quantity:
                raise HTTPException(status_code=400, detail="재고보다 많은 수량을 주문할 수 없습니다.")

            row["stock"] -= quantity

            return {
                "message" : "주문이 완료되었습니다." ,
                "customer" : customer ,
                "product_id" : row["id"] ,
                "product_name" : row["name"] ,
                "quantity" : quantity ,
                "total_price" : row["price"]*quantity ,
                "remaining_stock" : row["stock"] ,
            }

    raise HTTPException(status_code=404, detail="존재하는 상품만 주문할 수 있습니다.")