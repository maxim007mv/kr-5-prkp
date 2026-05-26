def test_create_task_success(client, user_headers):
    resp = client.post("/tasks/", json={
        "title": "Write tests",
        "description": "Cover all endpoints",
        "status": "todo",
        "priority": 3,
    }, headers=user_headers)
    assert resp.status_code == 201
    data = resp.json()
    assert data["id"] == 1
    assert data["title"] == "Write tests"
    assert data["owner_id"] == 1


def test_create_task_title_too_short(client, user_headers):
    resp = client.post("/tasks/", json={
        "title": "ab",
        "status": "todo",
        "priority": 1,
    }, headers=user_headers)
    assert resp.status_code == 422


def test_missing_user_id(client):
    resp = client.post("/tasks/", json={
        "title": "No auth task",
        "status": "todo",
        "priority": 1,
    })
    assert resp.status_code == 401


def test_task_isolation(client, user_headers, user_b_headers):
    client.post("/tasks/", json={
        "title": "User A task",
        "status": "todo",
        "priority": 1,
    }, headers=user_headers)
    client.post("/tasks/", json={
        "title": "User B task",
        "status": "todo",
        "priority": 1,
    }, headers=user_b_headers)

    resp = client.get("/tasks/", headers=user_headers)
    assert resp.status_code == 200
    tasks = resp.json()
    assert len(tasks) == 1
    assert tasks[0]["title"] == "User A task"


def test_filter_by_status(client, user_headers):
    client.post("/tasks/", json={"title": "Todo task", "status": "todo", "priority": 1}, headers=user_headers)
    client.post("/tasks/", json={"title": "Done task", "status": "done", "priority": 2}, headers=user_headers)

    resp = client.get("/tasks/?status=todo", headers=user_headers)
    assert len(resp.json()) == 1
    assert resp.json()[0]["title"] == "Todo task"


def test_filter_by_min_priority(client, user_headers):
    client.post("/tasks/", json={"title": "Low prio", "status": "todo", "priority": 1}, headers=user_headers)
    client.post("/tasks/", json={"title": "High prio", "status": "todo", "priority": 4}, headers=user_headers)

    resp = client.get("/tasks/?min_priority=3", headers=user_headers)
    assert len(resp.json()) == 1
    assert resp.json()[0]["title"] == "High prio"


def test_patch_status_success(client, user_headers):
    client.post("/tasks/", json={"title": "Patch me", "status": "todo", "priority": 1}, headers=user_headers)
    resp = client.patch("/tasks/1/status", json={"status": "in_progress"}, headers=user_headers)
    assert resp.status_code == 200
    assert resp.json()["status"] == "in_progress"


def test_patch_foreign_task_returns_404(client, user_headers, user_b_headers):
    client.post("/tasks/", json={"title": "User A task", "status": "todo", "priority": 1}, headers=user_headers)
    resp = client.patch("/tasks/1/status", json={"status": "done"}, headers=user_b_headers)
    assert resp.status_code == 404


def test_patch_nonexistent_task_returns_404(client, user_headers):
    resp = client.patch("/tasks/999/status", json={"status": "done"}, headers=user_headers)
    assert resp.status_code == 404


def test_get_foreign_task_returns_404(client, user_headers, user_b_headers):
    client.post("/tasks/", json={"title": "User A task", "status": "todo", "priority": 1}, headers=user_headers)
    resp = client.get("/tasks/1", headers=user_b_headers)
    assert resp.status_code == 404


def test_delete_task_success(client, user_headers):
    client.post("/tasks/", json={"title": "Delete me", "status": "todo", "priority": 1}, headers=user_headers)
    resp = client.delete("/tasks/1", headers=user_headers)
    assert resp.status_code == 204


def test_delete_foreign_task_returns_404(client, user_headers, user_b_headers):
    client.post("/tasks/", json={"title": "User A task", "status": "todo", "priority": 1}, headers=user_headers)
    resp = client.delete("/tasks/1", headers=user_b_headers)
    assert resp.status_code == 404


def test_health_check(client):
    resp = client.get("/health")
    assert resp.status_code == 200
    data = resp.json()
    assert data["status"] == "ok"
    assert "env" in data
