from httpx import AsyncClient


async def test_create_and_list_task(client: AsyncClient, auth_headers: dict[str, str]) -> None:
    payload = {"title": "buy bread", "priority": "high"}
    resp = await client.post("/api/tasks", json=payload, headers=auth_headers)
    assert resp.status_code == 201
    created = resp.json()
    assert created["title"] == payload["title"]
    assert created["priority"] == "high"
    assert created["done"] is False

    resp = await client.get("/api/tasks", headers=auth_headers)
    body = resp.json()
    assert body["total"] == 1
    assert body["items"][0]["id"] == created["id"]


async def test_filter_by_done_and_priority(
    client: AsyncClient, auth_headers: dict[str, str]
) -> None:
    await client.post("/api/tasks", json={"title": "a", "priority": "low"}, headers=auth_headers)
    high = await client.post(
        "/api/tasks", json={"title": "b", "priority": "high"}, headers=auth_headers
    )
    await client.patch(f"/api/tasks/{high.json()['id']}", json={"done": True}, headers=auth_headers)

    resp = await client.get("/api/tasks?done=true", headers=auth_headers)
    assert resp.json()["total"] == 1

    resp = await client.get("/api/tasks?priority=low", headers=auth_headers)
    assert resp.json()["total"] == 1
    assert resp.json()["items"][0]["title"] == "a"


async def test_update_task_partial(client: AsyncClient, auth_headers: dict[str, str]) -> None:
    created = await client.post("/api/tasks", json={"title": "old"}, headers=auth_headers)
    task_id = created.json()["id"]

    resp = await client.patch(
        f"/api/tasks/{task_id}",
        json={"title": "new", "done": True},
        headers=auth_headers,
    )
    assert resp.status_code == 200
    body = resp.json()
    assert body["title"] == "new"
    assert body["done"] is True
    # Priority untouched.
    assert body["priority"] == "medium"


async def test_delete_task(client: AsyncClient, auth_headers: dict[str, str]) -> None:
    created = await client.post("/api/tasks", json={"title": "x"}, headers=auth_headers)
    task_id = created.json()["id"]
    resp = await client.delete(f"/api/tasks/{task_id}", headers=auth_headers)
    assert resp.status_code == 204

    resp = await client.delete(f"/api/tasks/{task_id}", headers=auth_headers)
    assert resp.status_code == 404


async def test_tasks_are_user_scoped(client: AsyncClient) -> None:
    async def register_and_login(email: str) -> dict[str, str]:
        await client.post("/api/auth/register", json={"email": email, "password": "longpass123"})
        resp = await client.post(
            "/api/auth/login",
            data={"username": email, "password": "longpass123"},
        )
        return {"Authorization": f"Bearer {resp.json()['access_token']}"}

    alice = await register_and_login("alice@example.com")
    bob = await register_and_login("bob@example.com")

    created = await client.post("/api/tasks", json={"title": "alice"}, headers=alice)
    assert created.status_code == 201

    bob_list = await client.get("/api/tasks", headers=bob)
    assert bob_list.json()["total"] == 0

    # Bob cannot delete Alice's task.
    resp = await client.delete(f"/api/tasks/{created.json()['id']}", headers=bob)
    assert resp.status_code == 404
