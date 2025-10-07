
import asyncio
from typing import Dict, Any, Set
from fastapi import FastAPI, WebSocket, WebSocketDisconnect, HTTPException
from fastapi.responses import RedirectResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel

app = FastAPI(title="Real-time Task Board", version="1.0.0")
app.mount("/static", StaticFiles(directory="public"), name="static")

class Task(BaseModel):
    id: str
    title: str
    done: bool = False

DB: Dict[str, Dict[str, Any]] = {}
_connections: Set[WebSocket] = set()
_conn_lock = asyncio.Lock()

async def broadcast(message: Dict[str, Any]):
    dead = []
    async with _conn_lock:
        for ws in list(_connections):
            try:
                await ws.send_json(message)
            except Exception:
                dead.append(ws)
        for ws in dead:
            _connections.discard(ws)

@app.get("/", include_in_schema=False)
async def root():
    return RedirectResponse(url="/static/index.html")

@app.post("/tasks")
async def create_task(task: Task):
    DB[task.id] = task.model_dump()
    await broadcast({"type":"task.created", "task": DB[task.id]})
    return DB[task.id]

@app.patch("/tasks/{task_id}")
async def update_task(task_id: str, patch: Dict[str, Any]):
    if task_id not in DB:
        raise HTTPException(status_code=404, detail="not found")
    DB[task_id].update(patch)
    await broadcast({"type":"task.updated", "task": DB[task_id]})
    return DB[task_id]

@app.get("/tasks/{task_id}")
async def get_task(task_id: str):
    if task_id not in DB:
        raise HTTPException(status_code=404, detail="not found")
    return DB[task_id]

@app.websocket("/ws")
async def websocket_endpoint(ws: WebSocket):
    await ws.accept()
    async with _conn_lock:
        _connections.add(ws)
    try:
        await ws.send_json({"type":"welcome"})
        while True:
            await ws.receive_text()
    except WebSocketDisconnect:
        pass
    finally:
        async with _conn_lock:
            _connections.discard(ws)
