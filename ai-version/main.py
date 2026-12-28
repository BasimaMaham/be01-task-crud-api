from typing import Any, Optional

from fastapi import FastAPI, Request, Response, status
from fastapi.responses import JSONResponse
from pydantic import BaseModel, Field

app = FastAPI(
    title="To-Do List API",
    version="1.0.0",
    description="A simple in-memory REST API for managing to-do tasks.",
)


class Task(BaseModel):
    id: int
    title: str
    done: bool


class TaskCreate(BaseModel):
    title: str = Field(..., examples=["Buy groceries"])


class TaskUpdate(BaseModel):
    title: Optional[str] = Field(default=None, examples=["Buy groceries and milk"])
    done: Optional[bool] = Field(default=None, examples=[True])


# Pre-filled in-memory storage
tasks: list[dict[str, Any]] = [
    {"id": 1, "title": "Buy groceries", "done": False},
    {"id": 2, "title": "Write FastAPI tutorial", "done": True},
    {"id": 3, "title": "Walk the dog", "done": False},
]


def _next_id() -> int:
    return max((t["id"] for t in tasks), default=0) + 1


def _find_task(task_id: int) -> Optional[dict[str, Any]]:
    return next((t for t in tasks if t["id"] == task_id), None)


def _error(status_code: int, message: str) -> JSONResponse:
    return JSONResponse(status_code=status_code, content={"error": message})


@app.get("/", summary="Get API metadata and available endpoints")
def root() -> dict[str, Any]:
    return {
        "name": app.title,
        "version": app.version,
        "endpoints": [
            "GET /",
            "GET /health",
            "GET /tasks",
            "GET /tasks/{id}",
            "POST /tasks",
            "PUT /tasks/{id}",
            "DELETE /tasks/{id}",
        ],
    }


@app.get("/health", summary="Check API health status")
def health() -> dict[str, str]:
    return {"status": "ok"}


@app.get("/tasks", response_model=list[Task], summary="List all tasks")
def list_tasks() -> list[dict[str, Any]]:
    return tasks


@app.get("/tasks/{task_id}", response_model=Task, summary="Get a single task by ID")
def get_task(task_id: int):
    task = _find_task(task_id)
    if task is None:
        return _error(status.HTTP_404_NOT_FOUND, f"Task {task_id} not found")
    return task


@app.post(
    "/tasks",
    response_model=Task,
    status_code=status.HTTP_201_CREATED,
    summary="Create a new task",
    openapi_extra={
        "requestBody": {
            "required": True,
            "content": {
                "application/json": {"schema": TaskCreate.model_json_schema()}
            },
        }
    },
)
async def create_task(request: Request):
    try:
        body = await request.json()
    except Exception:
        return _error(status.HTTP_400_BAD_REQUEST, "Invalid JSON body")

    if not isinstance(body, dict):
        return _error(status.HTTP_400_BAD_REQUEST, "Request body must be a JSON object")

    title = body.get("title")
    if not isinstance(title, str) or not title.strip():
        return _error(
            status.HTTP_400_BAD_REQUEST,
            "Field 'title' is required and must be a non-empty string",
        )

    new_task = {"id": _next_id(), "title": title.strip(), "done": False}
    tasks.append(new_task)
    return JSONResponse(status_code=status.HTTP_201_CREATED, content=new_task)


@app.put(
    "/tasks/{task_id}",
    response_model=Task,
    summary="Update a task's title and/or completion status",
    openapi_extra={
        "requestBody": {
            "required": True,
            "content": {
                "application/json": {"schema": TaskUpdate.model_json_schema()}
            },
        }
    },
)
async def update_task(task_id: int, request: Request):
    task = _find_task(task_id)
    if task is None:
        return _error(status.HTTP_404_NOT_FOUND, f"Task {task_id} not found")

    try:
        body = await request.json()
    except Exception:
        return _error(status.HTTP_400_BAD_REQUEST, "Invalid JSON body")

    if not isinstance(body, dict) or not body:
        return _error(
            status.HTTP_400_BAD_REQUEST,
            "Request body must be a non-empty JSON object",
        )

    if "title" not in body and "done" not in body:
        return _error(
            status.HTTP_400_BAD_REQUEST,
            "Provide at least one field to update: 'title' or 'done'",
        )

    if "title" in body:
        title = body["title"]
        if not isinstance(title, str) or not title.strip():
            return _error(
                status.HTTP_400_BAD_REQUEST,
                "Field 'title' must be a non-empty string",
            )
        task["title"] = title.strip()

    if "done" in body:
        done = body["done"]
        if not isinstance(done, bool):
            return _error(
                status.HTTP_400_BAD_REQUEST,
                "Field 'done' must be a boolean",
            )
        task["done"] = done

    return task


@app.delete(
    "/tasks/{task_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    summary="Delete a task by ID",
)
def delete_task(task_id: int):
    task = _find_task(task_id)
    if task is None:
        return _error(status.HTTP_404_NOT_FOUND, f"Task {task_id} not found")

    tasks.remove(task)
    return Response(status_code=status.HTTP_204_NO_CONTENT)