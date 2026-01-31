from fastapi import status

from routers.users import get_current_user, get_db

from .utils import *

app.dependency_overrides[get_db] = override_get_db
app.dependency_overrides[get_current_user] = override_get_current_user


def test_return_user(test_user):
    response = client.get("/user/me")
    assert response.status_code == status.HTTP_200_OK
    assert response.json()["username"] == "testuser"
    assert response.json()["email"] == "testuser@example.com"
    assert response.json()["first_name"] == "Test"
    assert response.json()["last_name"] == "User"
    assert response.json()["role"] == "admin"
    assert response.json()["phone_number"] == "1234567890"


def test_change_password(test_user):
    response = client.post(
        "/user/me/change-password",
        json={"current_password": "p@ssword123", "new_password": "newp@ssword456"},
    )
    assert response.status_code == status.HTTP_204_NO_CONTENT
    
def test_change_password_invalid_current(test_user):
    response = client.post(
        "/user/me/change-password",
        json={"current_password": "wrongpassword", "new_password": "newp@ssword456"},
    )
    assert response.status_code == status.HTTP_400_BAD_REQUEST
    assert response.json()["detail"] == "Invalid current password"
    
def test_update_phone_number(test_user):
    response = client.put(
        "/user/me/update-phone",
        params={"phone_number": "0987654321"},
    )
    assert response.status_code == status.HTTP_204_NO_CONTENT
    # Verify the phone number was updated
    response = client.get("/user/me")
    assert response.status_code == status.HTTP_200_OK
    assert response.json()["phone_number"] == "0987654321"