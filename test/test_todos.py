from fastapi import status

from models import Todos
from routers.todos import get_current_user, get_db

from .utils import *

app.dependency_overrides[get_db] = override_get_db
app.dependency_overrides[get_current_user] = override_get_current_user


def test_read_all_authenticated(test_todo):
    response = client.get("/todos/")
    assert response.status_code == status.HTTP_200_OK
    assert response.json() == [
        {
            "id": test_todo.id,
            "title": "Test Todo",
            "description": "This is a test todo",
            "completed": False,
            "priority": 2,
            "owner_id": 1,
        }
    ]


def test_read_single_todo_authenticated(test_todo):
    response = client.get(f"/todos/todo/{test_todo.id}")
    assert response.status_code == status.HTTP_200_OK
    assert response.json() == {
        "id": test_todo.id,
        "title": "Test Todo",
        "description": "This is a test todo",
        "completed": False,
        "priority": 2,
        "owner_id": 1,
    }


def test_read_single_todo_not_found():
    response = client.get("/todos/todo/999")
    assert response.status_code == status.HTTP_404_NOT_FOUND
    assert response.json() == {"detail": "Todo not found"}


def test_create_todo_authenticated():
    request_data = {
        "title": "New Todo",
        "description": "This is a new todo",
        "completed": False,
        "priority": 3,
    }

    response = client.post("/todos/todo/", json=request_data)
    assert response.status_code == status.HTTP_201_CREATED

    # veruify object creation in DB
    db = TestingSessionLocal()
    todo_in_db = db.query(Todos).filter(Todos.id == 1).first()
    db.close()

    assert todo_in_db is not None, "Todo was not created in the database"
    assert todo_in_db.title == request_data["title"]
    assert todo_in_db.description == request_data["description"]
    assert todo_in_db.completed == request_data["completed"]
    assert todo_in_db.priority == request_data["priority"]
    assert todo_in_db.owner_id == 1


def test_update_todo(test_todo):
    update_data = {
        "title": "Updated Todo",
        "description": "This is an updated todo",
        "completed": True,
        "priority": 1,
    }

    response = client.put(f"/todos/todo/{test_todo.id}", json=update_data)
    assert response.status_code == status.HTTP_200_OK

    # verify object update in DB
    db = TestingSessionLocal()
    updated_todo = db.query(Todos).filter(Todos.id == test_todo.id).first()
    db.close()
    assert updated_todo is not None, "Updated todo not found in the database"
    assert updated_todo.title == update_data["title"]
    assert updated_todo.description == update_data["description"]
    assert updated_todo.completed == update_data["completed"]
    assert updated_todo.priority == update_data["priority"]


def test_update_todo_not_found(test_todo):
    update_data = {
        "title": "Updated Todo",
        "description": "This is an updated todo",
        "completed": True,
        "priority": 1,
    }

    response = client.put("/todos/todo/999", json=update_data)
    assert response.status_code == status.HTTP_404_NOT_FOUND
    assert response.json() == {"detail": "Todo not found"}


def test_delete_todo(test_todo):
    response = client.delete(f"/todos/todo/{test_todo.id}")
    assert response.status_code == status.HTTP_204_NO_CONTENT

    # verify object deletion in DB
    db = TestingSessionLocal()
    deleted_todo = db.query(Todos).filter(Todos.id == test_todo.id).first()
    db.close()
    assert deleted_todo is None, "Todo was not deleted from the database"


def test_delete_todo_not_found():
    response = client.delete("/todos/todo/999")
    assert response.status_code == status.HTTP_404_NOT_FOUND
    assert response.json() == {"detail": "Todo not found"}
