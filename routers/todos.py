from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, Path, Request
from fastapi.templating import Jinja2Templates
from pydantic import BaseModel, Field
from sqlalchemy.orm import Session
from starlette import status
from starlette.responses import RedirectResponse

from database import sessionLocal
from models import Todos

from .auth import get_current_user

templates = Jinja2Templates(directory="templates")

router = APIRouter(prefix="/todos", tags=["todos"])


def get_db():
    db = sessionLocal()
    try:
        yield db
    finally:
        db.close()


db_dependency = Annotated[Session, Depends(get_db)]
user_dependency = Annotated[dict, Depends(get_current_user)]


class TodoRequest(BaseModel):
    title: str = Field(min_length=3)
    description: str = Field(min_length=3, max_length=255)
    priority: int = Field(gt=0, lt=6)
    completed: bool


def redirect_to_login():
    redirect_response = RedirectResponse(
        url="/auth/login-page/", status_code=status.HTTP_302_FOUND
    )
    redirect_response.delete_cookie(key="access_token")
    return redirect_response


### Pages
@router.get("/todo-page/", status_code=status.HTTP_200_OK)
async def todo_page(request: Request, db: db_dependency):
    try:
        user = await get_current_user(request.cookies.get("access_token") or "")

        if user is None:
            return redirect_to_login()

        todos = db.query(Todos).filter(Todos.owner_id == user.get("id")).all()

        return templates.TemplateResponse(
            "todo.html", {"request": request, "todos": todos, "user": user}
        )

    except Exception:
        return redirect_to_login()


@router.get("/add-todo-page/", status_code=status.HTTP_200_OK)
async def add_todo_page(request: Request):
    try:
        user = await get_current_user(request.cookies.get("access_token") or "")

        if user is None:
            return redirect_to_login()

        return templates.TemplateResponse(
            "add-todo.html", {"request": request, "user": user}
        )

    except Exception:
        return redirect_to_login()


@router.get("/edit-todo-page/{todo_id}", status_code=status.HTTP_200_OK)
async def edit_todo_page(
    request: Request, db: db_dependency, todo_id: int = Path(gt=0)
):
    try:
        user = await get_current_user(request.cookies.get("access_token") or "")

        if user is None:
            return redirect_to_login()

        todo_model = (
            db.query(Todos)
            .filter(Todos.id == todo_id, Todos.owner_id == user.get("id"))
            .first()
        )
        if todo_model is None:
            return RedirectResponse(
                url="/todos/todo-page/", status_code=status.HTTP_302_FOUND
            )

        return templates.TemplateResponse(
            "edit-todo.html", {"request": request, "todo": todo_model, "user": user}
        )

    except Exception:
        return redirect_to_login()


### Endpoints
@router.get("/", status_code=status.HTTP_200_OK)
async def read_all(user: user_dependency, db: db_dependency):
    return db.query(Todos).filter(Todos.owner_id == user.get("id")).all()


@router.get("/todo/{todo_id}", status_code=status.HTTP_200_OK)
async def read_todo(
    user: user_dependency, db: db_dependency, todo_id: int = Path(gt=0)
):
    if user is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid user"
        )
    todo_model = (
        db.query(Todos)
        .filter(Todos.id == todo_id, Todos.owner_id == user.get("id"))
        .first()
    )
    if todo_model is not None:
        return todo_model
    raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Todo not found")


@router.post("/todo/", status_code=status.HTTP_201_CREATED)
async def create_todo(
    user: user_dependency, db: db_dependency, todo_request: TodoRequest
):
    if user is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid user"
        )
    todo_model = Todos(**todo_request.model_dump(), owner_id=user.get("id"))
    db.add(todo_model)
    db.commit()
    return todo_model


@router.put("/todo/{todo_id}", status_code=status.HTTP_200_OK)
async def update_todo(
    user: user_dependency,
    db: db_dependency,
    todo_request: TodoRequest,
    todo_id: int = Path(gt=0),
):
    if user is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid user"
        )
    todo_model = (
        db.query(Todos)
        .filter(Todos.id == todo_id)
        .filter(Todos.owner_id == user.get("id"))
        .first()
    )
    if todo_model is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="Todo not found"
        )
    for key, value in todo_request.model_dump().items():
        setattr(todo_model, key, value)
    db.add(todo_model)
    db.commit()
    return todo_model


@router.delete("/todo/{todo_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_todo(
    user: user_dependency, db: db_dependency, todo_id: int = Path(gt=0)
):
    if user is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid user"
        )
    todo_model = (
        db.query(Todos)
        .filter(Todos.id == todo_id)
        .filter(Todos.owner_id == user.get("id"))
        .first()
    )
    if todo_model is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="Todo not found"
        )
    db.query(Todos).filter(Todos.id == todo_id).filter(
        Todos.owner_id == user.get("id")
    ).delete()
    db.commit()
    return None
