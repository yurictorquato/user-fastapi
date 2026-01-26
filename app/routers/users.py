from http import HTTPStatus
from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.database import get_db_session
from app.models import User
from app.schemas import FilterPage, Message, UserList, UserPublic, UserSchema
from app.security import get_current_user, get_password_hash

router = APIRouter(prefix="/users", tags=["users"])

Session = Annotated[Session, Depends(get_db_session)]
CurrentUser = Annotated[User, Depends(get_current_user)]


@router.post("/", status_code=HTTPStatus.CREATED, response_model=UserPublic)
def create_user(user: UserSchema, db_session: Session):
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


@router.put("/{user_id}", response_model=UserPublic)
def update_user(
    user_id: int,
    user: UserSchema,
    db_session: Session,
    current_user: CurrentUser,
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


@router.get("/", status_code=HTTPStatus.OK, response_model=UserList)
def read_users(
    db_session: Session,
    filter_users: Annotated[FilterPage, Query()],
    current_user=CurrentUser,
):
    users = db_session.scalars(
        select(User).offset(filter_users.offset).limit(filter_users.limit)
    ).all()

    return UserList(users=users)


@router.delete("/{user_id}", response_model=Message)
def delete_user(
    user_id: int,
    db_session: Session,
    current_user: CurrentUser,
):
    if current_user.id != user_id:
        raise HTTPException(
            status_code=HTTPStatus.FORBIDDEN, detail="Not enough permissions"
        )

    db_session.delete(current_user)
    db_session.commit()

    return {"message": "User deleted"}


@router.get("/{user_id}", response_model=UserPublic)
def read_user_exercicio(user_id: int, db_session: Session):
    db_user = db_session.scalar(select(User).where(User.id == user_id))

    if not db_user:
        raise HTTPException(status_code=HTTPStatus.NOT_FOUND, detail="User not found")

    return db_user
