def test_users_me(client, user_headers):
    resp = client.get("/users/me", headers=user_headers)
    assert resp.status_code == 200
    data = resp.json()
    assert data["id"] == 1
    assert data["role"] == "user"


def test_admin_stats_forbidden_for_user(client, user_headers):
    resp = client.get("/admin/stats", headers=user_headers)
    assert resp.status_code == 403


def test_admin_stats_success_for_admin(client, admin_headers, user_headers):
    client.post("/tasks/", json={"title": "Task 1", "status": "todo", "priority": 1}, headers=user_headers)
    client.post("/tasks/", json={"title": "Task 2", "status": "done", "priority": 1}, headers=user_headers)

    resp = client.get("/admin/stats", headers=admin_headers)
    assert resp.status_code == 200
    data = resp.json()
    assert data["total_tasks"] == 2
    assert data["by_status"]["todo"] == 1
    assert data["by_status"]["done"] == 1


def test_user_cannot_delete_foreign_task(client, user_headers, user_b_headers):
    client.post("/tasks/", json={"title": "User A task", "status": "todo", "priority": 1}, headers=user_headers)
    resp = client.delete("/tasks/1", headers=user_b_headers)
    assert resp.status_code == 404


def test_admin_can_delete_any_task(client, user_headers, admin_headers):
    client.post("/tasks/", json={"title": "User A task", "status": "todo", "priority": 1}, headers=user_headers)
    resp = client.delete("/admin/tasks/1", headers=admin_headers)
    assert resp.status_code == 204

    # verify deleted
    resp = client.get("/tasks/1", headers=user_headers)
    assert resp.status_code == 404


def test_get_user_by_id(client, user_headers):
    resp = client.get("/users/42", headers=user_headers)
    assert resp.status_code == 200
    assert resp.json()["id"] == 42
