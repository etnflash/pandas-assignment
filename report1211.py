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
def get_products(size:int | None = None):
    if size is not None and size <= 0:
        raise HTTPException(status_code=400, detail="잘못된 입력")
    else:
        return {
            "count": len(products[:size]),
            "products" : products[:size]
        }


@app.get("/products/{product_id}")
def get_product(product_id: int):
    for prod in products:
        if prod["id"] == product_id:
            return prod
    raise HTTPException(status_code=404, detail="상품을 찾을 수 없습니다.")

class Product(BaseModel):
    name: str
    price: int
    stock: int

@app.post("/products", status_code=201)
def create_product(product: Product):
    product.name = product.name.strip()
    if product.name == "":
        raise HTTPException(status_code=400, detail = "제품명이 비어있습니다.")
    if product.price <= 0:
        raise HTTPException(status_code=400, detail = "가격을 잘못 입력했습니다.")
    if product.stock < 0 :
        raise HTTPException(status_code=400, detail = "재고가 잘못 입력됐습니다.")

    for prod in products:
        if prod["name"] == product.name:
            raise HTTPException(status_code=409, detail="중복된 제품명입니다.")

    product = {
        "id" : len(products)+1,
        "name": product.name,
        "price": product.price,
        "stock": product.stock
    }
    products.append(product)
    return product

@app.post("/orders")
def order_product(
        product_id:int = Form(...),
        quantity:int = Form(...),
        customer:str = Form(...),
):
    customer = customer.strip()
    if quantity <= 0:
        raise HTTPException(status_code=400, detail="수량을 잘못 입력했습니다.")
    if customer == "":
        raise HTTPException(status_code=400, detail="고객명을 입력해주십시오.")
    
    for prod in products:
        if prod["id"] == product_id:
            if prod["stock"] >= quantity:
                prod["stock"] -= quantity
                return {
                    "message": "주문이 완료되었습니다.",
                    "customer": customer,
                    "product_id": product_id,
                    "product_name": prod["name"],
                    "quantity": quantity,
                    "total_price": prod["price"] * quantity,
                    "remaining_stock": prod["stock"]
                }
            else:
                raise HTTPException(status_code=400, detail = "재고가 부족합니다.")


    raise HTTPException(status_code=404, detail="없는 제품입니다.")

