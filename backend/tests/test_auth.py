def register(client, **over):
    body = {"name": "Asha", "email": "asha@example.com", "password": "Passw0rd!", **over}
    return client.post("/api/auth/register", json=body)


def test_register_creates_user_without_exposing_password(client):
    res = register(client)
    assert res.status_code == 201
    body = res.json()
    assert body["email"] == "asha@example.com" and body["role"] == "user"
    assert "password" not in body and "password_hash" not in body


def test_register_cannot_self_assign_admin(client):
    assert register(client, role="admin").json()["role"] == "user"


def test_register_duplicate_email_rejected_case_insensitively(client):
    register(client)
    res = register(client, email="ASHA@example.com")
    assert res.status_code == 409 and "already" in res.json()["detail"]


def test_register_validates_input(client):
    assert register(client, email="not-an-email").status_code == 422
    assert register(client, password="short").status_code == 422


def test_login_returns_token_and_user(client):
    register(client)
    res = client.post("/api/auth/login", json={"email": "asha@example.com", "password": "Passw0rd!"})
    assert res.status_code == 200
    assert res.json()["access_token"] and res.json()["user"]["name"] == "Asha"


def test_login_rejects_wrong_password_and_unknown_user(client):
    register(client)
    bad = client.post("/api/auth/login", json={"email": "asha@example.com", "password": "nope-nope"})
    unknown = client.post("/api/auth/login", json={"email": "x@example.com", "password": "nope-nope"})
    assert bad.status_code == unknown.status_code == 401
    assert bad.json() == unknown.json()  # no user enumeration


def test_protected_endpoint_requires_valid_token(client):
    assert client.get("/api/events").status_code == 401
    assert client.get("/api/events", headers={"Authorization": "Bearer garbage"}).status_code == 401
