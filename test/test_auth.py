from datetime import timedelta

import pytest
from fastapi import HTTPException
from jose import jwt

from routers.auth import (
    ALGORITHM,
    SECRET_KEY,
    authenticate_user,
    create_access_token,
    get_current_user,
    get_db,
)

from .utils import *

app.dependency_overrides[get_db] = override_get_db


def test_authenticate_user(test_user):
    db = TestingSessionLocal()

    authenticated_user = authenticate_user(db, test_user.username, "p@ssword123")
    assert authenticated_user is not None
    assert authenticated_user.username == test_user.username

    non_existent_user = authenticate_user(db, "wrongusername", "wrongpassword")
    assert non_existent_user is False

    wrong_password_user = authenticate_user(db, test_user.username, "wrongpassword")
    assert wrong_password_user is False


def test_create_access_token():
    username = "testuser"
    user_id = 1
    role = "user"
    expires_delta = timedelta(minutes=30)

    token = create_access_token(
        username=username, user_id=user_id, role=role, expires_delta=expires_delta
    )

    decoded_token = jwt.decode(
        token, SECRET_KEY, algorithms=[ALGORITHM], options={"verify_signature": False}
    )
    assert decoded_token["sub"] == username
    assert decoded_token["id"] == user_id
    assert decoded_token["role"] == role

@pytest.mark.asyncio
async def test_get_current_user():
    encode = {"sub": "testuser", "id": 1, "role": "user"}
    token = jwt.encode(encode, SECRET_KEY, algorithm=ALGORITHM)
    
    user = await get_current_user(token=token)
    assert user["username"] == "testuser"
    assert user["id"] == 1
    assert user["user_role"] == "user"
    
    
@pytest.mark.asyncio
async def test_get_current_user_missing_payload():
    encode = {"id": 1, "role": "user"}  # Missing 'sub'
    token = jwt.encode(encode, SECRET_KEY, algorithm=ALGORITHM)
    
    with pytest.raises(HTTPException) as exc_info:
        await get_current_user(token=token)
        
    assert exc_info.value.status_code == 401
    assert exc_info.value.detail == "Could not validate credentials"