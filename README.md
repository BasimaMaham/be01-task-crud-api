# Task API (BE-01)

A lightweight in-memory CRUD API for managing a to-do list, built with Python and FastAPI for FlyRank's Backend AI Engineering track (Week 2).

## Run Locally

```bash
pip install -r requirements.txt
uvicorn main:app --reload
```

- API base URL: `http://localhost:8000`
- Interactive Swagger UI: `http://localhost:8000/docs`

## Endpoints

| Method | Path | Description | Status Codes |
| :--- | :--- | :--- | :--- |
| `GET` | `/` | API overview and endpoint list | `200` |
| `GET` | `/health` | Server health check | `200` |
| `GET` | `/tasks` | List tasks (supports `?done=`, `?search=`, `?limit=`, `?offset=`) | `200` |
| `GET` | `/tasks/{id}` | Get a single task | `200`, `404` |
| `POST` | `/tasks` | Create a new task | `201`, `400` |
| `PUT` | `/tasks/{id}` | Update a task's `title` and/or `done` | `200`, `400`, `404` |
| `DELETE` | `/tasks/{id}` | Delete a task | `204`, `404` |
| `GET` | `/stats` | Return total, done, and open task counts | `200` |
| `POST` | `/reset` | Restore the 3 default seed tasks | `200` |

## Sample `curl -i` Output

```text
HTTP/1.1 201 Created
date: Mon, 28 Dec 2026 19:12:04 GMT
server: uvicorn
content-length: 40
content-type: application/json

{"id":4,"title":"Buy milk","done":false}
```

## Swagger UI Screenshot

![Swagger UI](screenshot.png)

## The Mortality Experiment
After creating new tasks and restarting the Uvicorn server, `GET /tasks` only returned the original 3 seed tasks. This happens because the list lives purely in RAM (in-memory), which is cleared whenever the server stops—showing why real applications use databases.

## Why Real APIs Paginate (`limit` & `offset`)
Real production tables can hold millions of rows. Returning every row in one `GET /tasks` response wastes bandwidth, spikes memory usage, and slows down both the server and client. Pagination (`?limit=2&offset=1`) lets clients fetch predictable, manageable slices on demand.

## AI vs Me (Stage 7 Bonus)

### Prompt Used
> Build a simple in-memory to-do list REST API using Python and FastAPI.
>
> Requirements:
> - Store tasks in an in-memory Python list pre-filled with 3 example tasks. Each task has an integer id, a string title, and a boolean done field.
> - Include these endpoints: GET /, GET /health, GET /tasks, GET /tasks/{id} (404 with {"error": "Task <id> not found"}), POST /tasks (201, or 400 if title is missing/empty), PUT /tasks/{id} (404 or 400), DELETE /tasks/{id} (204, or 404).
> - Make sure Swagger UI works at /docs with clear one-line summaries for each endpoint.
> - Put everything in a single main.py file.

### Three Concrete Differences
1. **What the AI did better:** It defined Pydantic schemas (`Task`, `TaskCreate`, `TaskUpdate`), attached `response_model` and `openapi_extra` so Swagger UI displays exact request body examples, used named `fastapi.status` constants, and extracted small helper functions (`_next_id`, `_find_task`, `_error`) to avoid repeating code.
2. **What the AI missed or omitted:** Because my prompt only asked for the core CRUD endpoints, the AI did not include any of the extra features in my main version (`GET /stats`, `POST /reset`, filtering with `?done=`, search with `?search=`, or pagination with `?limit=`/`?offset=`).
3. **What my prompt forgot to specify (and what the AI silently decided):** My prompt didn't specify the format of the `endpoints` list in `GET /` (it returned full method+path strings like `"GET /tasks"` instead of `"/tasks"`), nor the exact wording of `400` validation errors (it returned `"Field 'title' is required and must be a non-empty string"` instead of `"cannot be empty"`).

### The Rematch
Because the AI already passed all my `curl` checks (`404`, `201`, and `400`) on the first try, tightening the prompt to include `endpoints` formatting, exact error strings, and query parameters (`done`, `search`, `limit`, `offset`) makes its output match my full API spec.