from typing import Optional
from fastapi import FastAPI, Query, Request, Response
from fastapi.responses import JSONResponse

app = FastAPI(
    title="Task API",
    description="An in-memory CRUD API for managing to-do tasks.",
    version="1.0",
)


def get_seed_tasks() -> list[dict]:
    return [
        {"id": 1, "title": "Set up FastAPI server", "done": True},
        {"id": 2, "title": "Build CRUD endpoints", "done": False},
        {"id": 3, "title": "Push project to GitHub", "done": False},
    ]


tasks: list[dict] = get_seed_tasks()


@app.get("/", summary="API overview and available endpoints")
def read_root():
    return {
        "name": "Task API",
        "version": "1.0",
        "endpoints": ["/tasks", "/health", "/stats", "/reset"],
    }


@app.get("/health", summary="Check if the server is alive")
def health_check():
    return {"status": "ok"}


@app.get("/stats", summary="Get task completion statistics")
def get_stats():
    total = len(tasks)
    done_count = sum(1 for t in tasks if t["done"])
    return {"total": total, "done": done_count, "open": total - done_count}


@app.post("/reset", summary="Reset tasks back to the 3 default example items")
def reset_tasks():
    global tasks
    tasks = get_seed_tasks()
    return {"message": "Tasks reset to default seed data", "tasks": tasks}


@app.get("/tasks", summary="List all tasks (supports filtering, search, and pagination)")
def list_tasks(
    done: Optional[bool] = Query(default=None, description="Filter by completion status"),
    search: Optional[str] = Query(default=None, description="Case-insensitive title search"),
    limit: Optional[int] = Query(default=None, ge=1, description="Max number of tasks to return"),
    offset: int = Query(default=0, ge=0, description="Number of tasks to skip"),
):
    result = tasks

    if done is not None:
        result = [t for t in result if t["done"] == done]

    if search is not None and search.strip():
        needle = search.strip().lower()
        result = [t for t in result if needle in t["title"].lower()]

    if limit is not None:
        result = result[offset : offset + limit]
    elif offset > 0:
        result = result[offset:]

    return result


@app.get("/tasks/{task_id}", summary="Get a single task by ID")
def get_task(task_id: int):
    task = next((t for t in tasks if t["id"] == task_id), None)
    if not task:
        return JSONResponse(
            status_code=404,
            content={"error": f"Task {task_id} not found"},
        )
    return task


@app.post("/tasks", status_code=201, summary="Create a new task")
async def create_task(request: Request):
    try:
        body = await request.json()
    except Exception:
        return JSONResponse(
            status_code=400,
            content={"error": "Invalid JSON body"},
        )

    if not isinstance(body, dict):
        return JSONResponse(
            status_code=400,
            content={"error": "Request body must be a JSON object"},
        )

    title = body.get("title")
    if not isinstance(title, str) or not title.strip():
        return JSONResponse(
            status_code=400,
            content={"error": "Field 'title' is required and cannot be empty"},
        )

    next_id = max((t["id"] for t in tasks), default=0) + 1
    new_task = {
        "id": next_id,
        "title": title.strip(),
        "done": False,
    }
    tasks.append(new_task)
    return new_task


@app.put("/tasks/{task_id}", summary="Update a task's title and/or done status")
async def update_task(task_id: int, request: Request):
    task = next((t for t in tasks if t["id"] == task_id), None)
    if not task:
        return JSONResponse(
            status_code=404,
            content={"error": f"Task {task_id} not found"},
        )

    try:
        body = await request.json()
    except Exception:
        return JSONResponse(
            status_code=400,
            content={"error": "Invalid JSON body"},
        )

    if not isinstance(body, dict) or ("title" not in body and "done" not in body):
        return JSONResponse(
            status_code=400,
            content={"error": "Provide at least 'title' or 'done' to update"},
        )

    if "title" in body:
        title = body["title"]
        if not isinstance(title, str) or not title.strip():
            return JSONResponse(
                status_code=400,
                content={"error": "Field 'title' must be a non-empty string"},
            )
        task["title"] = title.strip()

    if "done" in body:
        done = body["done"]
        if not isinstance(done, bool):
            return JSONResponse(
                status_code=400,
                content={"error": "Field 'done' must be a boolean (true/false)"},
            )
        task["done"] = done

    return task


@app.delete("/tasks/{task_id}", status_code=204, summary="Delete a task by ID")
def delete_task(task_id: int):
    task = next((t for t in tasks if t["id"] == task_id), None)
    if not task:
        return JSONResponse(
            status_code=404,
            content={"error": f"Task {task_id} not found"},
        )
    tasks.remove(task)
    return Response(status_code=204)