from fastapi import status

from routers.admin import get_current_user, get_db

from .utils import *

app.dependency_overrides[get_db] = override_get_db
app.dependency_overrides[get_current_user] = override_get_current_user


def test_admin_read_all_authenticated(test_todo):
    response = client.get("/admin/todo")
    assert response.status_code == status.HTTP_200_OK
    assert response.json() == [
        {
            "id": 1,
            "title": "Test Todo",
            "description": "This is a test todo",
            "completed": False,
            "owner_id": 1,
            "priority": 2,
        }
    ]


def test_admin_delete_todo_authenticated(test_todo):
    response = client.delete("/admin/todo/1")
    assert response.status_code == status.HTTP_204_NO_CONTENT

    db = TestingSessionLocal()
    todo_in_db = db.query(Todos).filter(Todos.id == 1).first()
    assert todo_in_db is None


def test_admin_delete_nonexistent_todo():
    response = client.delete("/admin/todo/999")
    assert response.status_code == status.HTTP_404_NOT_FOUND
    assert response.json() == {"detail": "Todo not found"}
