from fastapi.testclient import TestClient

# ---------------------------------------------------------------- POST /tasks


def test_create_task_valid_returns_201_with_full_body(client: TestClient):
    response = client.post(
        "/tasks",
        json={
            "title": "Write tests",
            "description": "Cover the CRUD routes",
            "status": "ToDo",
            "priority": "High",
            "assignee": "eyad",
        },
    )

    assert response.status_code == 201
    body = response.json()
    assert set(body) == {
        "id",
        "title",
        "description",
        "status",
        "priority",
        "assignee",
        "tags",
        "created_at",
        "updated_at",
    }
    assert body["id"]
    assert body["title"] == "Write tests"
    assert body["description"] == "Cover the CRUD routes"
    assert body["status"] == "ToDo"
    assert body["priority"] == "High"
    assert body["assignee"] == "eyad"
    assert body["created_at"]
    assert body["updated_at"]


def test_create_task_missing_title_returns_422(client: TestClient):
    response = client.post("/tasks", json={"description": "no title here"})

    assert response.status_code == 422
    assert "detail" in response.json()


def test_create_task_blank_title_returns_422(client: TestClient):
    response = client.post("/tasks", json={"title": "   "})

    assert response.status_code == 422
    assert "detail" in response.json()


def test_create_task_invalid_priority_returns_422(client: TestClient):
    response = client.post("/tasks", json={"title": "bad priority", "priority": "Urgent"})

    assert response.status_code == 422
    assert "detail" in response.json()


def test_create_task_unknown_field_returns_422(client: TestClient):
    response = client.post("/tasks", json={"title": "extra field", "owner": "nobody"})

    assert response.status_code == 422
    assert "detail" in response.json()


def test_create_task_without_tags_defaults_to_empty_list(client: TestClient):
    response = client.post("/tasks", json={"title": "no tags"})

    assert response.status_code == 201
    assert response.json()["tags"] == []


def test_create_task_with_tags_trims_and_deduplicates(client: TestClient):
    response = client.post(
        "/tasks",
        json={"title": "tagged", "tags": ["  backend ", "BACKEND", "urgent"]},
    )

    assert response.status_code == 201
    assert response.json()["tags"] == ["backend", "urgent"]


def test_create_task_blank_tag_returns_422(client: TestClient):
    response = client.post("/tasks", json={"title": "blank tag", "tags": ["   "]})

    assert response.status_code == 422
    assert "detail" in response.json()


def test_create_task_more_than_five_tags_returns_422(client: TestClient):
    response = client.post(
        "/tasks",
        json={"title": "too many", "tags": ["a", "b", "c", "d", "e", "f"]},
    )

    assert response.status_code == 422
    assert "detail" in response.json()


# ----------------------------------------------------------------- GET /tasks


def test_list_tasks_empty_returns_200_and_empty_list(client: TestClient):
    response = client.get("/tasks")

    assert response.status_code == 200
    assert response.json() == []


def test_list_tasks_filter_by_status_no_match_returns_200_and_empty_list(
    client: TestClient, created_task: dict
):
    assert created_task["status"] == "ToDo"

    response = client.get("/tasks", params={"status": "Done"})

    assert response.status_code == 200
    assert response.json() == []


def test_list_tasks_filter_by_priority_returns_only_matches(client: TestClient):
    high = client.post("/tasks", json={"title": "high one", "priority": "High"})
    low = client.post("/tasks", json={"title": "low one", "priority": "Low"})
    assert high.status_code == 201
    assert low.status_code == 201

    response = client.get("/tasks", params={"priority": "High"})

    assert response.status_code == 200
    body = response.json()
    assert len(body) == 1
    assert body[0]["id"] == high.json()["id"]
    assert body[0]["priority"] == "High"


def test_list_tasks_filter_by_tag_is_case_insensitive(client: TestClient):
    tagged = client.post("/tasks", json={"title": "tagged", "tags": ["Backend"]})
    other = client.post("/tasks", json={"title": "other", "tags": ["frontend"]})
    assert tagged.status_code == 201
    assert other.status_code == 201

    response = client.get("/tasks", params={"tag": "BACKEND"})

    assert response.status_code == 200
    body = response.json()
    assert len(body) == 1
    assert body[0]["id"] == tagged.json()["id"]


def test_list_tasks_filter_by_tag_no_match_returns_200_and_empty_list(
    client: TestClient,
):
    created = client.post("/tasks", json={"title": "tagged", "tags": ["backend"]})
    assert created.status_code == 201

    response = client.get("/tasks", params={"tag": "nope"})

    assert response.status_code == 200
    assert response.json() == []


# ----------------------------------------------------------- GET /tasks/{id}


def test_get_task_by_id_returns_task(client: TestClient, created_task: dict):
    response = client.get(f"/tasks/{created_task['id']}")

    assert response.status_code == 200
    assert response.json() == created_task


def test_get_task_by_id_not_found_returns_404_with_detail(client: TestClient):
    response = client.get("/tasks/does-not-exist")

    assert response.status_code == 404
    assert response.json()["detail"] == "Task with id does-not-exist not found"


# --------------------------------------------------------- PATCH /tasks/{id}


def test_patch_partial_update_keeps_other_fields(client: TestClient, created_task: dict):
    response = client.patch(
        f"/tasks/{created_task['id']}", json={"priority": "High"}
    )

    assert response.status_code == 200
    body = response.json()
    assert body["priority"] == "High"
    assert body["id"] == created_task["id"]
    assert body["title"] == created_task["title"]
    assert body["description"] == created_task["description"]
    assert body["status"] == created_task["status"]
    assert body["assignee"] == created_task["assignee"]
    assert body["created_at"] == created_task["created_at"]


def test_patch_unrelated_field_preserves_tags(client: TestClient):
    created = client.post("/tasks", json={"title": "tagged", "tags": ["backend"]})
    assert created.status_code == 201

    response = client.patch(
        f"/tasks/{created.json()['id']}", json={"priority": "High"}
    )

    assert response.status_code == 200
    assert response.json()["tags"] == ["backend"]


def test_patch_empty_tags_list_removes_all_tags(client: TestClient):
    created = client.post("/tasks", json={"title": "tagged", "tags": ["backend"]})
    assert created.status_code == 201

    response = client.patch(f"/tasks/{created.json()['id']}", json={"tags": []})

    assert response.status_code == 200
    assert response.json()["tags"] == []


def test_patch_null_tags_returns_422_and_keeps_tags(client: TestClient):
    created = client.post("/tasks", json={"title": "tagged", "tags": ["backend"]})
    assert created.status_code == 201
    task_id = created.json()["id"]

    response = client.patch(f"/tasks/{task_id}", json={"tags": None})

    assert response.status_code == 422
    assert "detail" in response.json()
    assert client.get(f"/tasks/{task_id}").json()["tags"] == ["backend"]


def test_patch_not_found_returns_404(client: TestClient):
    response = client.patch("/tasks/missing-id", json={"title": "renamed"})

    assert response.status_code == 404
    assert response.json()["detail"] == "Task with id missing-id not found"


def test_patch_valid_transition_todo_to_inprogress_returns_200(
    client: TestClient, created_task: dict
):
    assert created_task["status"] == "ToDo"

    response = client.patch(
        f"/tasks/{created_task['id']}", json={"status": "InProgress"}
    )

    assert response.status_code == 200
    assert response.json()["status"] == "InProgress"


def test_patch_invalid_transition_todo_to_done_returns_422(
    client: TestClient, created_task: dict
):
    assert created_task["status"] == "ToDo"

    response = client.patch(f"/tasks/{created_task['id']}", json={"status": "Done"})

    assert response.status_code == 422
    assert "Invalid status transition from ToDo to Done" in response.json()["detail"]


def test_patch_same_status_returns_422(client: TestClient, created_task: dict):
    assert created_task["status"] == "ToDo"

    response = client.patch(f"/tasks/{created_task['id']}", json={"status": "ToDo"})

    assert response.status_code == 422
    assert "Invalid status transition from ToDo to ToDo" in response.json()["detail"]


def test_patch_status_outside_enum_returns_422_with_pydantic_detail(
    client: TestClient, created_task: dict
):
    # Wrong-cased "done" would be ToDo -> Done if the enum coerced case, which
    # the transition rule also rejects — so the detail shape is what proves the
    # model rejected it first.
    assert created_task["status"] == "ToDo"

    response = client.patch(f"/tasks/{created_task['id']}", json={"status": "done"})

    assert response.status_code == 422
    detail = response.json()["detail"]
    assert isinstance(detail, list)
    assert detail[0]["loc"] == ["body", "status"]
    assert detail[0]["input"] == "done"
    assert "ToDo" in detail[0]["msg"]
    assert "Invalid status transition" not in str(detail)
    assert client.get(f"/tasks/{created_task['id']}").json() == created_task


# -------------------------------------------------------- DELETE /tasks/{id}


def test_delete_existing_returns_204_no_body(client: TestClient, created_task: dict):
    response = client.delete(f"/tasks/{created_task['id']}")

    assert response.status_code == 204
    assert response.content == b""
    assert client.get(f"/tasks/{created_task['id']}").status_code == 404


def test_delete_missing_returns_404(client: TestClient):
    response = client.delete("/tasks/missing-id")

    assert response.status_code == 404
    assert response.json()["detail"] == "Task with id missing-id not found"
