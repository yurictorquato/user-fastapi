from http import HTTPStatus

from fastapi import FastAPI

from app.routers import users, auth
from app.schemas import Message

app = FastAPI(title="Minha API")

app.include_router(users.router)
app.include_router(auth.router)


@app.get("/", status_code=HTTPStatus.OK, response_model=Message)
def read_root():
    return {"message": "Olá Mundo!"}
