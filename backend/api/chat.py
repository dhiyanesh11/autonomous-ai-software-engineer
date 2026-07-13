import asyncio
import os
import json
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
from fastapi import APIRouter, WebSocket, WebSocketDisconnect, HTTPException
from models.schemas import ChatRequest, ChatResponse
from agents.manager_agent import ManagerAgent
from utils.history_manager import HistoryManager

router = APIRouter()
executor = ThreadPoolExecutor(max_workers=5)
WORKSPACE_DIR = Path(__file__).resolve().parent.parent / "workspace"


# 1. Standard POST Chat Route
@router.post("/chat", response_model=ChatResponse)
def chat(request: ChatRequest):
    reply = ManagerAgent.run(request.message)
    return ChatResponse(response=reply)


# 2. WebSocket Real-time Chat Route
@router.websocket("/ws/chat")
async def websocket_chat(websocket: WebSocket):
    await websocket.accept()
    loop = asyncio.get_running_loop()

    # Event emitter helper
    def send_event(event_type: str, data: dict):
        asyncio.run_coroutine_threadsafe(
            websocket.send_json({"type": event_type, "data": data}),
            loop
        )

    try:
        while True:
            # Receive prompt payload
            data = await websocket.receive_json()
            message = data.get("message")
            if not message:
                continue

            # Run pipeline in a background thread so the async websocket remains responsive
            def run_in_thread():
                try:
                    ManagerAgent.run(message, on_event=send_event)
                except Exception as e:
                    send_event("error", {"error": str(e)})

            executor.submit(run_in_thread)

    except WebSocketDisconnect:
        pass


# 3. Workspace File Tree Explorer Route
def get_file_tree(dir_path: Path) -> list:
    tree = []
    try:
        for entry in sorted(dir_path.iterdir(), key=lambda e: (not e.is_dir(), e.name.lower())):
            if entry.name in [".git", "__pycache__", "node_modules", ".idea", ".vscode"]:
                continue
            relative_path = str(entry.relative_to(WORKSPACE_DIR)).replace("\\", "/")
            if entry.is_dir():
                tree.append({
                    "name": entry.name,
                    "path": relative_path,
                    "is_dir": True,
                    "children": get_file_tree(entry)
                })
            else:
                tree.append({
                    "name": entry.name,
                    "path": relative_path,
                    "is_dir": False
                })
    except Exception:
        pass
    return tree


@router.get("/api/workspace/files")
def list_workspace_files():
    if not WORKSPACE_DIR.exists():
        return []
    return get_file_tree(WORKSPACE_DIR)


# 4. Workspace File Viewer Route
@router.get("/api/workspace/file")
def read_workspace_file(path: str):
    try:
        # Resolve path safely relative to WORKSPACE_DIR
        resolved_path = (WORKSPACE_DIR / path).resolve()
        if not str(resolved_path).startswith(str(WORKSPACE_DIR.resolve())):
            raise HTTPException(status_code=403, detail="Access denied: outside workspace bounds")

        if not resolved_path.exists() or not resolved_path.is_file():
            raise HTTPException(status_code=404, detail="File not found")

        content = resolved_path.read_text(encoding="utf-8")
        return {"content": content}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


# 5. Task History Fetching Route
@router.get("/api/history")
def get_task_history():
    return HistoryManager.get_all()


# 6. Settings Configuration Routes
@router.get("/api/settings")
def get_settings():
    env_file = Path(__file__).resolve().parent.parent / ".env"
    data = {
        "OPENROUTER_API_KEY": "",
        "MODEL": "qwen2.5-coder:7b",
        "MAX_TOKENS": "4096",
        "TEMPERATURE": "0.2",
        "workspace_path": str(WORKSPACE_DIR)
    }
    if env_file.exists():
        try:
            for line in env_file.read_text(encoding="utf-8").splitlines():
                if "=" in line:
                    key, val = line.split("=", 1)
                    data[key.strip()] = val.strip()
        except Exception:
            pass
    return data


@router.post("/api/settings")
def save_settings(payload: dict):
    env_file = Path(__file__).resolve().parent.parent / ".env"
    try:
        lines = []
        for k, v in payload.items():
            if k == "workspace_path":
                continue
            lines.append(f"{k}={v}")
        env_file.write_text("\n".join(lines) + "\n", encoding="utf-8")
        return {"success": True}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))