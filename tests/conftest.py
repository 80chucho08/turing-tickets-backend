"""Fixtures compartidas.

Los tests usan una base aparte (tickets_test) en el mismo Postgres de Docker, así nunca tocan
los datos de desarrollo. Cada test corre dentro de una transacción que se deshace al terminar:
todos empiezan con la base vacía y no dependen del orden.
"""

import os
from collections.abc import Generator

import psycopg
import pytest
from fastapi.testclient import TestClient
from sqlalchemy import Connection, create_engine
from sqlalchemy.engine import make_url
from sqlalchemy.orm import Session

from app.core.security import create_access_token, hash_password
from app.db.base import Base
from app.db.session import get_db
from app.main import app
from app.models import Category, Ticket, User, UserRole

TEST_DATABASE_URL = os.getenv(
    "TEST_DATABASE_URL",
    "postgresql+psycopg://tickets:tickets@localhost:5433/tickets_test",
)
PASSWORD = "secreta123"


def _create_database_if_missing(url: str) -> None:
    """Crea la base de tests si no existe (se conecta a 'postgres' para poder hacer CREATE DATABASE)."""
    db_url = make_url(url)
    admin_dsn = db_url.set(drivername="postgresql", database="postgres").render_as_string(hide_password=False)
    with psycopg.connect(admin_dsn, autocommit=True) as conn:
        exists = conn.execute("SELECT 1 FROM pg_database WHERE datname = %s", (db_url.database,)).fetchone()
        if not exists:
            conn.execute(f'CREATE DATABASE "{db_url.database}"')


@pytest.fixture(scope="session")
def connection() -> Generator[Connection, None, None]:
    """Una conexión para toda la corrida; el esquema se crea desde los modelos."""
    _create_database_if_missing(TEST_DATABASE_URL)
    engine = create_engine(TEST_DATABASE_URL)
    Base.metadata.drop_all(engine)
    Base.metadata.create_all(engine)
    with engine.connect() as conn:
        yield conn
    Base.metadata.drop_all(engine)
    engine.dispose()


@pytest.fixture
def db(connection: Connection) -> Generator[Session, None, None]:
    """Sesión dentro de una transacción externa: los commit() de los services se vuelven
    savepoints y al final se hace rollback de todo."""
    transaction = connection.begin()
    session = Session(bind=connection, join_transaction_mode="create_savepoint", expire_on_commit=False)
    try:
        yield session
    finally:
        session.close()
        transaction.rollback()


@pytest.fixture
def client(db: Session) -> Generator[TestClient, None, None]:
    """Cliente HTTP que usa la sesión de test en lugar de la base real."""
    app.dependency_overrides[get_db] = lambda: db
    with TestClient(app) as test_client:
        yield test_client
    app.dependency_overrides.clear()


def _make_user(db: Session, name: str, email: str, role: UserRole) -> User:
    user = User(name=name, email=email, password_hash=hash_password(PASSWORD), role=role)
    db.add(user)
    db.flush()
    return user


@pytest.fixture
def user(db: Session) -> User:
    return _make_user(db, "María López", "maria@test.com", UserRole.USER)


@pytest.fixture
def other_user(db: Session) -> User:
    return _make_user(db, "Carlos Ruiz", "carlos@test.com", UserRole.USER)


@pytest.fixture
def admin(db: Session) -> User:
    return _make_user(db, "Ana Torres", "ana@test.com", UserRole.ADMIN)


@pytest.fixture
def category(db: Session) -> Category:
    category = Category(name="Hardware", description="Equipos y periféricos")
    db.add(category)
    db.flush()
    return category


@pytest.fixture
def make_ticket(db: Session, category: Category):
    """Fábrica de tickets: make_ticket(autor, status=..., priority=..., title=...)."""

    def _make(author: User, **overrides) -> Ticket:
        values = {
            "title": "La impresora no imprime",
            "description": "Sale una hoja en blanco cada vez que imprimo.",
            "category_id": category.id,
            "created_by": author.id,
        }
        ticket = Ticket(**(values | overrides))
        db.add(ticket)
        db.flush()
        return ticket

    return _make


def auth_headers(user: User) -> dict[str, str]:
    return {"Authorization": f"Bearer {create_access_token(user.id, user.role.value)}"}


@pytest.fixture
def user_headers(user: User) -> dict[str, str]:
    return auth_headers(user)


@pytest.fixture
def other_user_headers(other_user: User) -> dict[str, str]:
    return auth_headers(other_user)


@pytest.fixture
def admin_headers(admin: User) -> dict[str, str]:
    return auth_headers(admin)
