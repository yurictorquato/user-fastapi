from dataclasses import asdict

import pytest

from app.models import User
from sqlalchemy import select


@pytest.mark.asyncio
def test_create_user(session, mock_db_time):
    with mock_db_time(model=User) as time:
        new_user = User(username="alice", password="secret", email="teste@test")
        session.add(new_user)
        session.commit()

    user = session.scalar(select(User).where(User.username == "alice"))

    user_dict = {
        "id": user.id,
        "username": user.username,
        "password": user.password,
        "email": user.email,
        "created_at": user.created_at,
        "updated_at": user.updated_at,
    }

    assert user_dict == {
        "id": 1,
        "username": "alice",
        "password": "secret",
        "email": "teste@test",
        "created_at": time,
        "updated_at": time,
    }
