from http import HTTPStatus

from fastapi import Depends, HTTPException, APIRouter
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.database import get_db_session
from app.models import User
from app.schemas import UserPublic, UserSchema
from app.security import get_current_user, get_password_hash


router = APIRouter()


@app.post("/users/", status_code=HTTPStatus.CREATED, response_model=UserPublic)
def create_user(user: UserSchema, db_session: Session = Depends(get_db_session)):
    db_user = db_session.scalar(
        select(User).where(
            (User.username == user.username) | (User.email == user.email)
        )
    )

    if db_user:
        if db_user.username == user.username:
            raise HTTPException(
                status_code=HTTPStatus.CONFLICT,
                detail="Username already exists",
            )
        elif db_user.email == user.email:
            raise HTTPException(
                status_code=HTTPStatus.CONFLICT,
                detail="Email already exists",
            )

    db_user = User(
        username=user.username,
        password=get_password_hash(user.password),
        email=user.email,
    )

    db_session.add(db_user)
    db_session.commit()
    db_session.refresh(db_user)

    return db_user


@app.put("/users/{user_id}", response_model=UserPublic)
def update_user(
    user_id: int,
    user: UserSchema,
    db_session: Session = Depends(get_db_session),
    current_user: User = Depends(get_current_user),
):
    if current_user.id != user_id:
        raise HTTPException(
            status_code=HTTPStatus.FORBIDDEN, detail="Not enough permissions"
        )

    try:
        current_user.username = user.username
        current_user.password = get_password_hash(user.password)
        current_user.email = user.email

        db_session.add(current_user)
        db_session.commit()
        db_session.refresh(current_user)

        return current_user

    except IntegrityError:
        raise HTTPException(
            status_code=HTTPStatus.CONFLICT,
            detail="Username or Email already exists",
        )


@app.get("/users/", status_code=HTTPStatus.OK, response_model=UserList)
def read_users(
    offset: int = 0,
    limit: int = 100,
    db_session: Session = Depends(get_db_session),
    current_user=Depends(get_current_user),
):
    users = db_session.scalars(select(User).offset(offset).limit(limit))
    return {"users": users}


@app.delete("/users/{user_id}", response_model=Message)
def delete_user(
    user_id: int,
    db_session: Session = Depends(get_db_session),
    current_user: User = Depends(get_current_user),
):
    if current_user.id != user_id:
        raise HTTPException(
            status_code=HTTPStatus.FORBIDDEN, detail="Not enough permissions"
        )

    db_session.delete(current_user)
    db_session.commit()

    return {"message": "User deleted"}


@app.get("/users/{user_id}", response_model=UserPublic)
def read_user_exercicio(user_id: int, db_session: Session = Depends(get_db_session)):
    db_user = db_session.scalar(select(User).where(User.id == user_id))

    if not db_user:
        raise HTTPException(status_code=HTTPStatus.NOT_FOUND, detail="User not found")

    return db_user
