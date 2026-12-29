import os

import psycopg
from fastapi import FastAPI, Form, Request
from fastapi.responses import RedirectResponse
from fastapi.templating import Jinja2Templates

DATABASE_URL = os.getenv("DATABASE_URL", "postgresql://postgres:postgres@localhost:5432/taskdb")

app = FastAPI()
templates = Jinja2Templates(directory="templates")


def run(query, params=()):
    with psycopg.connect(DATABASE_URL) as conn:
        conn.execute("CREATE TABLE IF NOT EXISTS tasks (id SERIAL PRIMARY KEY, title TEXT NOT NULL)")
        # upgrades the table that already exists on the server
        conn.execute("ALTER TABLE tasks ADD COLUMN IF NOT EXISTS done BOOLEAN NOT NULL DEFAULT FALSE")
        cursor = conn.execute(query, params)
        return cursor.fetchall() if cursor.description else []


@app.get("/")
def home(request: Request):
    tasks = run("SELECT id, title, done FROM tasks ORDER BY id")
    return templates.TemplateResponse(request, "index.html", {"tasks": tasks})


@app.post("/tasks")
def add_task(title: str = Form()):
    run("INSERT INTO tasks (title) VALUES (%s)", (title,))
    return RedirectResponse("/", status_code=303)


@app.post("/tasks/{task_id}/done")
def complete_task(task_id: int):
    run("UPDATE tasks SET done = TRUE WHERE id = %s", (task_id,))
    return RedirectResponse("/", status_code=303)


@app.post("/tasks/{task_id}/delete")
def delete_task(task_id: int):
    run("DELETE FROM tasks WHERE id = %s", (task_id,))
    return RedirectResponse("/", status_code=303)