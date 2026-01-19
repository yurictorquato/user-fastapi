from sqlalchemy import create_engine
from sqlalchemy.orm import Session

from app.models import Base
from app.settings import settings

engine = create_engine(settings.DATABASE_URL)

Base.metadata.create_all(bind=engine)


def get_db_session():
    """Dependency que fornece uma sessão no banco de dados"""

    with Session(engine) as session:
        yield session
