
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
import sqlite3
import os

app = FastAPI(
    title="LIFEVERSE 3D API",
    description="Student Life Management Backend",
    version="1.0.0"
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=False,
    allow_methods=["*"],
    allow_headers=["*"],
)

DB_PATH = os.getenv("DB_PATH", "lifeverse.db")

def connect_db():
    connection = sqlite3.connect(DB_PATH)
    connection.row_factory = sqlite3.Row
    return connection

def create_tables():
    with connect_db() as db:
        db.execute("""
            CREATE TABLE IF NOT EXISTS tasks (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                title TEXT NOT NULL,
                completed INTEGER DEFAULT 0
            )
        """)
        db.execute("""
            CREATE TABLE IF NOT EXISTS projects (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL,
                link TEXT DEFAULT ''
            )
        """)
        db.commit()

create_tables()

class TaskCreate(BaseModel):
    title: str

class TaskUpdate(BaseModel):
    completed: bool

class ProjectCreate(BaseModel):
    name: str
    link: str = ""

@app.get("/")
def home():
    return {
        "project": "LIFEVERSE 3D",
        "message": "Student Universe API is running!",
        "version": "1.0.0"
    }

@app.get("/health")
def health():
    return {"status": "healthy", "database": "connected"}

@app.get("/tasks")
def get_tasks():
    with connect_db() as db:
        rows = db.execute(
            "SELECT * FROM tasks ORDER BY id DESC"
        ).fetchall()
        return [dict(row) for row in rows]

@app.post("/tasks")
def add_task(task: TaskCreate):
    title = task.title.strip()
    if not title:
        raise HTTPException(400, "Task title is required")

    with connect_db() as db:
        cursor = db.execute(
            "INSERT INTO tasks (title) VALUES (?)",
            (title,)
        )
        db.commit()
        return {
            "id": cursor.lastrowid,
            "title": title,
            "completed": 0
        }

@app.patch("/tasks/{task_id}")
def update_task(task_id: int, data: TaskUpdate):
    with connect_db() as db:
        cursor = db.execute(
            "UPDATE tasks SET completed=? WHERE id=?",
            (int(data.completed), task_id)
        )
        db.commit()

        if cursor.rowcount == 0:
            raise HTTPException(404, "Task not found")

        return {"message": "Task updated successfully"}

@app.delete("/tasks/{task_id}")
def delete_task(task_id: int):
    with connect_db() as db:
        cursor = db.execute(
            "DELETE FROM tasks WHERE id=?",
            (task_id,)
        )
        db.commit()

        if cursor.rowcount == 0:
            raise HTTPException(404, "Task not found")

        return {"message": "Task deleted successfully"}

@app.get("/projects")
def get_projects():
    with connect_db() as db:
        rows = db.execute(
            "SELECT * FROM projects ORDER BY id DESC"
        ).fetchall()
        return [dict(row) for row in rows]

@app.post("/projects")
def add_project(project: ProjectCreate):
    name = project.name.strip()
    if not name:
        raise HTTPException(400, "Project name is required")

    with connect_db() as db:
        cursor = db.execute(
            "INSERT INTO projects (name, link) VALUES (?, ?)",
            (name, project.link.strip())
        )
        db.commit()

        return {
            "id": cursor.lastrowid,
            "name": name,
            "link": project.link
        }
