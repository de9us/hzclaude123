from httpx import AsyncClient


async def test_register_and_login(client: AsyncClient) -> None:
    payload = {"email": "alice@example.com", "password": "topsecret123"}
    resp = await client.post("/api/auth/register", json=payload)
    assert resp.status_code == 201
    assert resp.json()["email"] == payload["email"]

    login = await client.post(
        "/api/auth/login",
        data={"username": payload["email"], "password": payload["password"]},
    )
    assert login.status_code == 200
    body = login.json()
    assert body["token_type"] == "bearer"
    assert body["access_token"]
    assert body["expires_in"] > 0


async def test_duplicate_registration_is_conflict(client: AsyncClient) -> None:
    payload = {"email": "bob@example.com", "password": "topsecret123"}
    await client.post("/api/auth/register", json=payload)
    resp = await client.post("/api/auth/register", json=payload)
    assert resp.status_code == 409


async def test_login_wrong_password(client: AsyncClient) -> None:
    payload = {"email": "carol@example.com", "password": "topsecret123"}
    await client.post("/api/auth/register", json=payload)
    resp = await client.post(
        "/api/auth/login",
        data={"username": payload["email"], "password": "wrong-one-12345"},
    )
    assert resp.status_code == 401


async def test_protected_route_requires_token(client: AsyncClient) -> None:
    resp = await client.get("/api/tasks")
    assert resp.status_code == 401
