import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from backend.database import Base, get_db
from backend.main import app
from backend.models.user import UserRole
from backend.schemas.auth import RegisterRequest
from backend.services.user_service import create_user

SQLITE_TEST_URL = "sqlite:///:memory:"

# StaticPool garantit que TOUTES les connexions utilisent le même fichier mémoire.
# Sans ça, chaque session SQLAlchemy ouvrirait une connexion distincte → base vide.
_engine = create_engine(
    SQLITE_TEST_URL,
    connect_args={"check_same_thread": False},
    poolclass=StaticPool,
)
_TestSession = sessionmaker(autocommit=False, autoflush=False, bind=_engine)


@pytest.fixture(autouse=True)
def reset_db():
    """Recrée toutes les tables avant chaque test, les détruit après."""
    Base.metadata.create_all(bind=_engine)
    yield
    Base.metadata.drop_all(bind=_engine)


@pytest.fixture
def db():
    session = _TestSession()
    try:
        yield session
    finally:
        session.close()


@pytest.fixture
def client(db):
    def override_get_db():
        yield db

    app.dependency_overrides[get_db] = override_get_db
    # Sans context manager : évite de déclencher le lifespan (qui écrirait dans la vraie DB)
    yield TestClient(app)
    app.dependency_overrides.clear()


# --- Fixtures utilisateurs ---

@pytest.fixture
def user_payload():
    return {"email": "user@test.com", "full_name": "Test User", "password": "password123"}


@pytest.fixture
def admin_payload():
    return {"email": "admin@test.com", "full_name": "Admin User", "password": "admin1234"}


@pytest.fixture
def registered_user(client, user_payload):
    resp = client.post("/auth/register", json=user_payload)
    assert resp.status_code == 201
    return resp.json()


@pytest.fixture
def registered_admin(client, db, admin_payload):
    data = RegisterRequest(**admin_payload)
    user = create_user(db, data)
    user.role = UserRole.admin
    db.commit()
    db.refresh(user)
    return {"id": user.id, "email": user.email, "full_name": user.full_name}


@pytest.fixture
def user_token(client, registered_user, user_payload):
    resp = client.post("/auth/login", json={
        "email": user_payload["email"],
        "password": user_payload["password"],
    })
    assert resp.status_code == 200
    return resp.json()["access_token"]


@pytest.fixture
def admin_token(client, registered_admin, admin_payload):
    resp = client.post("/auth/login", json={
        "email": admin_payload["email"],
        "password": admin_payload["password"],
    })
    assert resp.status_code == 200
    return resp.json()["access_token"]


def auth_headers(token: str) -> dict:
    return {"Authorization": f"Bearer {token}"}
