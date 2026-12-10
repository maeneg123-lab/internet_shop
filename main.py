import types

from fastapi import FastAPI, Request, Form
from fastapi.responses import HTMLResponse, RedirectResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from datetime import datetime
from fastapi.responses import JSONResponse
import hashlib
from fastapi import FastAPI, Request, Form, Depends, HTTPException
from fastapi.responses import RedirectResponse
import uuid

from unicodedata import category

from fordost import destanation, search_city, order

passwordhech = ""

orders = []

cdek_data_for_dost = {"Client_id" : "", "Secret" : ""}

products = [
  {"ID": 1, "Name": "Футболка Porsche Carrera S", "Price": 2500, "weight": 200, "Category": "Одежда", "url": "https://basket-45.wbbasket.ru/vol12849/part1284933/1284933248/images/big/1.webp"},
  {"ID": 2, "Name": "Худи DriveStyle GT3", "Price": 4500, "weight": 600, "Category": "Одежда", "url": "https://avatars.mds.yandex.net/i?id=382c4c9f18b7046c0c2b10e281224b4b_l-5305537-images-thumbs&n=13"},
  {"ID": 3, "Name": "Брелок Поршень Porsche", "Price": 800, "weight": 50, "Category": "Аксессуары", "url": "https://avatars.mds.yandex.net/i?id=42f12f9f19fd7eb36470bc9d06dd3cdd_l-5573137-images-thumbs&n=13"},
  {"ID": 4, "Name": "Коврик для мыши с логотипом", "Price": 1200, "weight": 150, "Category": "Аксессуары", "url": "https://ir.ozone.ru/s3/multimedia-1-a/7136700166.jpg"},
  {"ID": 5, "Name": "Кепка BMW M Power", "Price": 1800, "weight": 100, "Category": "Одежда", "url": "https://img-edg.joomcdn.net/f2712476dde0089c7cd9144afd1547bd7419e77f_original.jpeg"},
  {"ID": 6, "Name": "Модель Porsche 911 GT3 RS", "Price": 5500, "weight": 400, "Category": "Модели и уход", "url": "https://alfamodeli.ru/photo/WAP0205200TGT3.jpg"},
  {"ID": 7, "Name": "Набор для ухода за авто", "Price": 3200, "weight": 800, "Category": "Модели и уход", "url": "https://koleso.ru/themes/tireshop2/images/product/cache/800_800/1769082659_c1933b08ca145305404b.jpg"},
  {"ID": 8, "Name": "Стикерпак Автолюбитель", "Price": 500, "weight": 20, "Category": "Аксессуары", "url": "https://a.allegroimg.com/original/11bb4c/3ef1cfa7412fb553d8ca46f5fb2d/Oplatek-na-Tort-PORSCHE-Dekoracja-do-Tortu-wydruk-Cukrowy-A4"}
]

categories = [{"name":"все" ,"url": ""}, {"name":"Аксессуары" ,"url": "acs"}, {"name":"Одежда" , "url" : "clothes"}, {"name":"Модели и уход" ,"url": "models"}]

new_id = 2
koky = []

app = FastAPI()

# Подключаем статику и шаблоны
app.mount("/static", StaticFiles(directory="static"), name="static")
templates = Jinja2Templates(directory="templates")


# 1. Главная страница
@app.get("/", response_class=HTMLResponse)
async def read_root(request: Request):
    total = 0
    for i in koky:
        if i['kok'] == request.cookies.get("test_site_session"):
            for v in i['value']:
                for p in products:
                    if p["ID"] == v:
                        total += p["Price"]
    new = 1
    for i in products:
        i['New'] = new
        new += 1
    response = templates.TemplateResponse(request=request, name="index.html", context={"products": products, "total": total, "categories": categories, "name" : "все"})
    prov = False
    for i in koky:
        if request.cookies.get("test_site_session") == i['kok']:
            prov = True
    if prov != True:
        kok = str(uuid.uuid4())
        response.set_cookie(key="test_site_session", value=kok, max_age=60 * 60 * 24 * 365 * 1, httponly=True)
        koky.append({"kok":kok, "value":[], "city" : ""})
    return response

@app.get("/category_page/{name}", response_class=HTMLResponse)
async def models_page(request: Request, name : str):
    for i in categories:
        if i["url"] == name:
            return category(request, i['name'])

def category(request, name):
    total = 0
    for i in koky:
        if i['kok'] == request.cookies.get("test_site_session"):
            for v in i['value']:
                for p in products:
                    if p["ID"] == v:
                        total += p["Price"]
    p = []
    new = 1
    for i in products:
        if i['Category'] == name:
            i['New'] = new
            p.append(i)
            new += 1
    response = templates.TemplateResponse(request=request, name="index.html", context={"products": p, "total": total, "categories": categories, "name" : name})
    prov = False
    for i in koky:
        if request.cookies.get("test_site_session") == i['kok']:
            prov = True
    if prov != True:
        kok = str(uuid.uuid4())
        response.set_cookie(key="test_site_session", value=kok, max_age=60 * 60 * 24 * 365 * 1, httponly=True)
        koky.append({"kok":kok, "value":[], "city" : ""})
    return response

@app.get("/admin", response_class=HTMLResponse)
async def read_root(request: Request):
    return templates.TemplateResponse(request=request, name="admin.html", context={"products": products, "orders": orders, "categories": categories})

@app.get("/edit_cdek_dost", response_class=HTMLResponse)
async def read_root(request: Request):
    return templates.TemplateResponse(request=request, name="edit_cdek.html", context={"client" : cdek_data_for_dost['Client_id'], "secret" : cdek_data_for_dost['Secret']})


@app.get("/korzin", response_class=HTMLResponse)
async def read_root(request: Request):
    prov = False
    print(request.cookies.get("test_site_session"))
    for i in koky:
        print(i)
        if request.cookies.get("test_site_session") == i['kok']:
            prov = True
    if prov != True:
        print("redirect")
        return RedirectResponse(url=f"/", status_code=303)
    korzin = []
    total = 0
    for i in koky:
        if i['kok'] == request.cookies.get("test_site_session"):
            for v in i['value']:
                for p in products:
                    if p["ID"] == v:
                        korzin.append({"Name":p["Name"], "Price":p["Price"]})
                        total += p["Price"]
    print(korzin)
    return templates.TemplateResponse(request=request, name="korxin.html", context={"korzin": korzin, "total": total})

@app.get("/order", response_class=HTMLResponse)
async def read_root(request: Request):
    prov = False
    print(request.cookies.get("test_site_session"))
    for i in koky:
        print(i)
        if request.cookies.get("test_site_session") == i['kok']:
            prov = True
    if prov != True:
        print("redirect")
        return RedirectResponse(url=f"/", status_code=303)
    korzin = []
    total = 0
    for i in koky:
        if i['kok'] == request.cookies.get("test_site_session"):
            for v in i['value']:
                for p in products:
                    if p["ID"] == v:
                        korzin.append({"Name":p["Name"], "Price":p["Price"]})
                        total += p["Price"]
    print(korzin)
    return templates.TemplateResponse(request=request, name="create_order.html", context={"total": total})

@app.get("/kor/{id}", response_class=HTMLResponse)
async def read_root(request: Request, id: int):
    prov = False
    for i in koky:
        if request.cookies.get("test_site_session") == i['kok']:
            print("s1")
            prov = True
    if prov != True:
        print("redirect")
        return RedirectResponse(url=f"/", status_code=303)
    for i in koky:
        if request.cookies.get("test_site_session") == i['kok']:
            if id not in i['value']:
                i['value'].append(id)
    return RedirectResponse(url=f"/", status_code=303)

@app.get("/add_cat", response_class=HTMLResponse)
async def read_root(request: Request, name: str = Form(...), url : str = Form(...)):
    categories.append({"Name":name, "url" : url})
    return RedirectResponse(url=f"/admin", status_code=303)

@app.post("/cdek_edit/{name}", response_class=HTMLResponse)
async def read_root(request: Request, name: str, amount : str = Form(...)):
    if name == "client":
        cdek_data_for_dost['Client_id'] = amount
    if name == "secret":
        cdek_data_for_dost["Secret"] = amount
    return RedirectResponse(url=f"/admin", status_code=303)

@app.post("/edit_p/{name}/{id}", response_class=HTMLResponse)
async def read_root(request: Request, id: int, name: str, amount : str = Form(...)):
    for i in products:
        if i['ID'] == id:
            if name == "name":
                i["Name"] = amount
            if name == "weight":
                i["weight"] = amount
            if name == "price":
                i["Price"] = amount
            if name == "url":
                i["url"] = amount
            if name == "category":
                i["Category"] = amount
    return RedirectResponse(url=f"/admin", status_code=303)

@app.get("/edit_poruct/{id}", response_class=HTMLResponse)
async def read_root(request: Request, id: int):
    for i in products:
        if i['ID'] == id:
            return templates.TemplateResponse(request=request, name="product_edit.html", context={"name": i['Name'], "url": i['url'], "price" : i['Price'], "id": i['ID'], "weight": i['weight'], "categories": categories, "category": i['Category']})

@app.get("/del_p/{id}", response_class=HTMLResponse)
async def read_root(request: Request, id: int):
    for i in products:
        if i['ID'] == id:
            products.remove(i)
    return RedirectResponse(url=f"/admin", status_code=303)

@app.get("/del_category", response_class=HTMLResponse)
async def read_root(request: Request, category : str = Form(...)):
    for i in categories:
        if i['name'] == category:
            categories.remove(i)
    return RedirectResponse(url=f"/admin", status_code=303)

@app.get("/product/{id}", response_class=HTMLResponse)
async def read_root(request: Request, id: int):
    for i in products:
        if i['ID'] == id:
            return templates.TemplateResponse(request=request, name="product.html", context={"name": i['Name'], "url": i['url'], "price" : i['Price'], "ID": i['ID']})

@app.post("/add_p", response_class=HTMLResponse)
async def read_root(request: Request, name: str = Form(...), cost: str = Form(...), weight: str = Form(...), category: str = Form(...), url: str = Form(...)):
    global new_id
    new_id = new_id + 1
    products.append({"ID":new_id, "Name":name, "Price":cost, "weight":weight, "Category":category, "url" : url})
    return RedirectResponse(url=f"/admin", status_code=303)

@app.post("/dost", response_class=HTMLResponse)
async def read_root(request: Request, name: str = Form(...)):
    prov = False
    for i in koky:
        if request.cookies.get("test_site_session") == i['kok']:
            print("s1")
            prov = True
            i['city'] = name
    if prov != True:
        print("redirect")
        return RedirectResponse(url=f"/", status_code=303)
    cost_dost = destanation("рязань", name)
    total = 0
    for i in koky:
        if i['kok'] == request.cookies.get("test_site_session"):
            for v in i['value']:
                for p in products:
                    if p["ID"] == v:
                        total += p["Price"]
    total += cost_dost[0]['Sum']
    return templates.TemplateResponse(request=request, name="pay.html", context={"cost_dost": cost_dost, "total": total})

@app.post("/paying", response_class=HTMLResponse)
async def read_root(request: Request, address: str = Form(...)):
    global orders
    prov = False
    for i in koky:
        if request.cookies.get("test_site_session") == i['kok']:
            print("s1")
            prov = True
            city = i['city']
    if prov != True:
        print("redirect")
        return RedirectResponse(url=f"/", status_code=303)
    result = payed()
    total = 0
    weight = 0
    if result == True:
        for i in koky:
            if i['kok'] == request.cookies.get("test_site_session"):
                for v in i['value']:
                    for p in products:
                        if p["ID"] == v:
                            total += p["Price"]
                            weight += p["weight"]
        result_order = order(city, weight, "товары из интернет-магазина", total, 1, address)
        for i in koky:
            if request.cookies.get("test_site_session") == i['kok']:
                if id not in i['value']:
                    i['value'] = []
        orders.append(result_order)
    return templates.TemplateResponse(request=request, name="result.html", context={"result": result_order})

def payed():
    return True