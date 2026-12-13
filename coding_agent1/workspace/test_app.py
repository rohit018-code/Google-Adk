import os
import pytest
from fastapi.testclient import TestClient
from app import app

client = TestClient(app)

@pytest.fixture(autouse=True)
def setup_fresh_db(tmp_path, monkeypatch):
    db_file = tmp_path / "test_todos.db"
    monkeypatch.setenv("DB_PATH", str(db_file))

def test_create_todo_default_values():
    response = client.post("/todos", json={"title": "Buy groceries"})
    assert response.status_code == 201
    data = response.json()
    assert data["id"] == 1
    assert data["title"] == "Buy groceries"
    assert data["description"] == ""
    assert data["completed"] is False

def test_create_todo_full_values():
    payload = {
        "title": "Clean house",
        "description": "Sweep and mop all rooms",
        "completed": True
    }
    response = client.post("/todos", json=payload)
    assert response.status_code == 201
    data = response.json()
    assert data["id"] == 1
    assert data["title"] == "Clean house"
    assert data["description"] == "Sweep and mop all rooms"
    assert data["completed"] is True

def test_list_todos():
    response = client.get("/todos")
    assert response.status_code == 200
    assert response.json() == []

    client.post("/todos", json={"title": "Task 1"})
    client.post("/todos", json={"title": "Task 2"})

    response = client.get("/todos")
    assert response.status_code == 200
    todos = response.json()
    assert len(todos) == 2
    assert todos[0]["title"] == "Task 1"
    assert todos[1]["title"] == "Task 2"

def test_get_todo_by_id():
    client.post("/todos", json={"title": "Read book", "description": "Chapter 1-3"})
    
    response = client.get("/todos/1")
    assert response.status_code == 200
    data = response.json()
    assert data["id"] == 1
    assert data["title"] == "Read book"
    assert data["description"] == "Chapter 1-3"

def test_get_todo_not_found():
    response = client.get("/todos/999")
    assert response.status_code == 404
    assert response.json() == {"detail": "Todo not found"}

def test_update_todo():
    client.post("/todos", json={"title": "Exercise"})
    
    update_payload = {"title": "Exercise 30 mins", "completed": True}
    response = client.put("/todos/1", json=update_payload)
    assert response.status_code == 200
    data = response.json()
    assert data["id"] == 1
    assert data["title"] == "Exercise 30 mins"
    assert data["completed"] is True

def test_update_todo_not_found():
    response = client.put("/todos/999", json={"title": "Non-existent"})
    assert response.status_code == 404
    assert response.json() == {"detail": "Todo not found"}

def test_delete_todo():
    client.post("/todos", json={"title": "Temporary Task"})
    
    response = client.delete("/todos/1")
    assert response.status_code == 200
    
    response = client.get("/todos/1")
    assert response.status_code == 404

def test_delete_todo_not_found():
    response = client.delete("/todos/999")
    assert response.status_code == 404
    assert response.json() == {"detail": "Todo not found"}

def test_toggle_todo_both_directions():
    create_resp = client.post("/todos", json={"title": "Toggle test task", "completed": False})
    todo_id = create_resp.json()["id"]

    # Toggle from False to True
    response = client.patch(f"/todos/{todo_id}/toggle")
    assert response.status_code == 200
    data = response.json()
    assert data["id"] == todo_id
    assert data["title"] == "Toggle test task"
    assert data["completed"] is True

    # Toggle back from True to False
    response = client.patch(f"/todos/{todo_id}/toggle")
    assert response.status_code == 200
    data = response.json()
    assert data["id"] == todo_id
    assert data["completed"] is False

def test_toggle_todo_not_found():
    response = client.patch("/todos/999/toggle")
    assert response.status_code == 404
    assert response.json() == {"detail": "Todo not found"}
