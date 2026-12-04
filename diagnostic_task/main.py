from fastapi import FastAPI

app = FastAPI()

items = [
    {"id": 1, "name": "Laptop"},
    {"id": 2, "name": "Keyboard"},
    {"id": 3, "name": "Mouse"}
]


@app.get("/items")
def get_items():
    return items