import os
import sqlite3
from typing import List, Optional
from fastapi import FastAPI, HTTPException, status
from pydantic import BaseModel

app = FastAPI(title="Todo API")

def get_db_connection() -> sqlite3.Connection:
    db_path = os.getenv("DB_PATH", "todos.db")
    conn = sqlite3.connect(db_path)
    conn.row_factory = sqlite3.Row
    conn.execute("""
        CREATE TABLE IF NOT EXISTS todos (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            title TEXT NOT NULL,
            description TEXT NOT NULL DEFAULT '',
            completed INTEGER NOT NULL DEFAULT 0
        )
    """)
    return conn

class TodoCreate(BaseModel):
    title: str
    description: str = ""
    completed: bool = False

class TodoUpdate(BaseModel):
    title: Optional[str] = None
    description: Optional[str] = None
    completed: Optional[bool] = None

class TodoResponse(BaseModel):
    id: int
    title: str
    description: str = ""
    completed: bool = False

@app.post("/todos", response_model=TodoResponse, status_code=status.HTTP_201_CREATED)
@app.post("/todos/", response_model=TodoResponse, status_code=status.HTTP_201_CREATED)
def create_todo(todo: TodoCreate):
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute(
        "INSERT INTO todos (title, description, completed) VALUES (?, ?, ?)",
        (todo.title, todo.description, 1 if todo.completed else 0),
    )
    todo_id = cursor.lastrowid
    conn.commit()
    conn.close()

    return {
        "id": todo_id,
        "title": todo.title,
        "description": todo.description,
        "completed": todo.completed,
    }

@app.get("/todos", response_model=List[TodoResponse])
@app.get("/todos/", response_model=List[TodoResponse])
def list_todos():
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT id, title, description, completed FROM todos")
    rows = cursor.fetchall()
    conn.close()

    return [
        {
            "id": row["id"],
            "title": row["title"],
            "description": row["description"],
            "completed": bool(row["completed"]),
        }
        for row in rows
    ]

@app.get("/todos/{todo_id}", response_model=TodoResponse)
def get_todo(todo_id: int):
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT id, title, description, completed FROM todos WHERE id = ?", (todo_id,))
    row = cursor.fetchone()
    conn.close()

    if not row:
        raise HTTPException(status_code=404, detail="Todo not found")

    return {
        "id": row["id"],
        "title": row["title"],
        "description": row["description"],
        "completed": bool(row["completed"]),
    }

@app.put("/todos/{todo_id}", response_model=TodoResponse)
def update_todo(todo_id: int, todo_update: TodoUpdate):
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT id, title, description, completed FROM todos WHERE id = ?", (todo_id,))
    row = cursor.fetchone()

    if not row:
        conn.close()
        raise HTTPException(status_code=404, detail="Todo not found")

    current_title = row["title"]
    current_description = row["description"]
    current_completed = bool(row["completed"])

    update_data = todo_update.model_dump(exclude_unset=True)
    new_title = update_data.get("title", current_title)
    new_description = update_data.get("description", current_description)
    new_completed = update_data.get("completed", current_completed)

    cursor.execute(
        "UPDATE todos SET title = ?, description = ?, completed = ? WHERE id = ?",
        (new_title, new_description, 1 if new_completed else 0, todo_id),
    )
    conn.commit()
    conn.close()

    return {
        "id": todo_id,
        "title": new_title,
        "description": new_description,
        "completed": new_completed,
    }

@app.delete("/todos/{todo_id}", status_code=status.HTTP_200_OK)
def delete_todo(todo_id: int):
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT id, title, description, completed FROM todos WHERE id = ?", (todo_id,))
    row = cursor.fetchone()

    if not row:
        conn.close()
        raise HTTPException(status_code=404, detail="Todo not found")

    deleted_todo = {
        "id": row["id"],
        "title": row["title"],
        "description": row["description"],
        "completed": bool(row["completed"]),
    }

    cursor.execute("DELETE FROM todos WHERE id = ?", (todo_id,))
    conn.commit()
    conn.close()

    return {"message": "Todo deleted successfully", "todo": deleted_todo}

@app.patch("/todos/{todo_id}/toggle", response_model=TodoResponse)
@app.patch("/todos/{todo_id}/toggle/", response_model=TodoResponse)
def toggle_todo(todo_id: int):
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT id, title, description, completed FROM todos WHERE id = ?", (todo_id,))
    row = cursor.fetchone()

    if not row:
        conn.close()
        raise HTTPException(status_code=404, detail="Todo not found")

    new_completed = not bool(row["completed"])

    cursor.execute(
        "UPDATE todos SET completed = ? WHERE id = ?",
        (1 if new_completed else 0, todo_id),
    )
    conn.commit()
    conn.close()

    return {
        "id": row["id"],
        "title": row["title"],
        "description": row["description"],
        "completed": new_completed,
    }
