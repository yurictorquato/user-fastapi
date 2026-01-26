import pytest
import pytest_asyncio
from fastapi.testclient import TestClient
from sqlalchemy.ext.asyncio import AsyncSession, create_async_engine
from sqlalchemy.pool import StaticPool

from app.database import get_db_session
from app.main import app
from app.models import Base, User
from app.security import get_password_hash


@pytest_asyncio.fixture(scope="session")
async def engine():
    engine = create_async_engine(
        url="sqlite+aiosqlite:///:memory:",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )

    try:
        # Cria as tabelas apenas uma vez para todos os testes
        async with engine.begin() as conn:
            await conn.run_sync(Base.metadata.create_all)

        yield engine
    finally:
        # Garante que a "piscina" de conexões seja esvaziada
        await engine.dispose()


@pytest_asyncio.fixture
async def session(engine):
    # Abre uma conexão dedicada para esse teste
    connection = await engine.connect()

    # Inicia uma transação externa
    transaction = await connection.begin()

    # Cria uma sessão vinculada a essa transação
    async with AsyncSession(connection, expire_on_commit=False) as session:
        try:
            yield session  # O teste acontece aqui
        finally:
            # Não importa se o teste deu erro, limpa tudo
            await transaction.rollback()
            await connection.close()


@pytest_asyncio.fixture
async def user(session):
    password = "testtest"

    user = User(
        username="Teste",
        email="teste@test.com",
        password=get_password_hash(password),
    )

    session.add(user)
    await (
        session.flush()
    )  # Envia ao banco para gerar o ID, mas não salva as informações de imediato
    await session.refresh(user)  # Atualiza o objeto com os dados do banco

    user.clean_password = password

    return user


@pytest.fixture
def client(session):  # Por enquanto não tem await
    def get_session_override():
        return session

    with TestClient(app) as client:
        # Substituí a sessão real pela sessão de teste com rollback
        app.dependency_overrides[get_db_session] = get_session_override

        yield client

    # Limpa a "sessão fake" para não afetar os demais testes
    app.dependency_overrides.clear()


@pytest.fixture
def token(client, user):
    # 1. Faz o POST para a rota de token
    response = client.post(
        url="/auth/token",
        data={"username": user.email, "password": user.clean_password},
    )  # Faz o login com o usuário criado na fixture anterior

    # 2. Extrai o token do JSON que a API retornou
    return response.json()["access_token"]  # Retorna apenas a str do token
