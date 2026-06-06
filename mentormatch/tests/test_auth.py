"""Auth: registration, login, JWT, and error paths."""
from tests.conftest import auth_header, register


def test_register_student_returns_user(client):
    resp = register(client, "stud@uni.ro", role="student", field="Engineering")
    assert resp.status_code == 201, resp.text
    body = resp.json()
    assert body["email"] == "stud@uni.ro"
    assert body["role"] == "student"
    assert "id" in body
    # Password must never be returned.
    assert "password" not in body
    assert "hashed_password" not in body


def test_register_mentor_returns_user(client):
    resp = register(client, "mentor@corp.ro", role="mentor", expertise="Engineering")
    assert resp.status_code == 201, resp.text
    assert resp.json()["role"] == "mentor"


def test_register_duplicate_email_rejected(client):
    register(client, "dup@uni.ro")
    resp = register(client, "dup@uni.ro")
    assert resp.status_code == 400


def test_login_returns_bearer_token(client):
    register(client, "stud@uni.ro")
    resp = client.post(
        "/auth/login", json={"email": "stud@uni.ro", "password": "pw12345"}
    )
    assert resp.status_code == 200, resp.text
    body = resp.json()
    assert body["token_type"] == "bearer"
    assert body["access_token"]


def test_login_wrong_password_rejected(client):
    register(client, "stud@uni.ro")
    resp = client.post(
        "/auth/login", json={"email": "stud@uni.ro", "password": "wrong"}
    )
    assert resp.status_code == 401


def test_login_unknown_email_rejected(client):
    resp = client.post(
        "/auth/login", json={"email": "ghost@uni.ro", "password": "pw12345"}
    )
    assert resp.status_code == 401


def test_token_grants_access_to_me(client):
    register(client, "stud@uni.ro", field="Engineering")
    headers = auth_header(client, "stud@uni.ro")
    resp = client.get("/me", headers=headers)
    assert resp.status_code == 200, resp.text
    assert resp.json()["user"]["email"] == "stud@uni.ro"


def test_me_without_token_rejected(client):
    resp = client.get("/me")
    assert resp.status_code == 401
