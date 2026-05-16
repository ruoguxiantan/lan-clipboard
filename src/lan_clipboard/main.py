from __future__ import annotations

import asyncio
from pathlib import Path
from typing import Annotated

import uvicorn
from fastapi import (
    Body,
    FastAPI,
    HTTPException,
    Request,
    WebSocket,
    WebSocketDisconnect,
    status,
)
from fastapi.responses import HTMLResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from pydantic import BaseModel

from lan_clipboard.clipboard_store import ClipboardSnapshot, ClipboardStore
from lan_clipboard.settings import load_settings

PACKAGE_DIR = Path(__file__).resolve().parent


class ClipboardUpdate(BaseModel):
    text: str


class ConnectionManager:
    def __init__(self) -> None:
        self._connections: set[WebSocket] = set()
        self._lock = asyncio.Lock()

    async def connect(self, websocket: WebSocket) -> None:
        await websocket.accept()
        async with self._lock:
            self._connections.add(websocket)

    async def disconnect(self, websocket: WebSocket) -> None:
        async with self._lock:
            self._connections.discard(websocket)

    async def broadcast(self, snapshot: ClipboardSnapshot) -> None:
        async with self._lock:
            connections = list(self._connections)

        stale: list[WebSocket] = []
        for websocket in connections:
            try:
                await websocket.send_json(snapshot.to_dict())
            except RuntimeError:
                stale.append(websocket)

        if stale:
            async with self._lock:
                for websocket in stale:
                    self._connections.discard(websocket)


def create_app(token: str | None = None) -> FastAPI:
    app = FastAPI(title="LAN Clipboard")
    app.state.clipboard_store = ClipboardStore()
    app.state.connection_manager = ConnectionManager()
    app.state.access_token = token

    templates = Jinja2Templates(directory=str(PACKAGE_DIR / "templates"))
    app.mount(
        "/static",
        StaticFiles(directory=str(PACKAGE_DIR / "static")),
        name="static",
    )

    def assert_request_token(request: Request) -> None:
        expected = app.state.access_token
        if not expected:
            return

        provided = request.headers.get("X-Clipboard-Token") or request.query_params.get(
            "token"
        )
        if provided != expected:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Invalid or missing clipboard token.",
            )

    def websocket_token_is_valid(websocket: WebSocket) -> bool:
        expected = app.state.access_token
        if not expected:
            return True
        provided = websocket.headers.get("X-Clipboard-Token") or websocket.query_params.get(
            "token"
        )
        return provided == expected

    @app.get("/health")
    async def health() -> dict[str, str]:
        return {"status": "ok"}

    @app.get("/", response_class=HTMLResponse)
    async def index(request: Request) -> HTMLResponse:
        assert_request_token(request)
        return templates.TemplateResponse(
            request,
            "index.html",
            {"token": request.query_params.get("token", "")},
        )

    @app.get("/api/clipboard")
    async def get_clipboard(request: Request) -> dict[str, str | int]:
        assert_request_token(request)
        store: ClipboardStore = app.state.clipboard_store
        snapshot = await store.snapshot()
        return snapshot.to_dict()

    @app.put("/api/clipboard")
    async def update_clipboard(
        request: Request,
        payload: Annotated[ClipboardUpdate, Body()],
    ) -> dict[str, str | int]:
        assert_request_token(request)
        store: ClipboardStore = app.state.clipboard_store
        manager: ConnectionManager = app.state.connection_manager
        snapshot = await store.set_text(payload.text)
        await manager.broadcast(snapshot)
        return snapshot.to_dict()

    @app.delete("/api/clipboard")
    async def clear_clipboard(request: Request) -> dict[str, str | int]:
        assert_request_token(request)
        store: ClipboardStore = app.state.clipboard_store
        manager: ConnectionManager = app.state.connection_manager
        snapshot = await store.clear()
        await manager.broadcast(snapshot)
        return snapshot.to_dict()

    @app.websocket("/ws/clipboard")
    async def clipboard_websocket(websocket: WebSocket) -> None:
        if not websocket_token_is_valid(websocket):
            await websocket.close(code=status.WS_1008_POLICY_VIOLATION)
            return

        store: ClipboardStore = app.state.clipboard_store
        manager: ConnectionManager = app.state.connection_manager
        await manager.connect(websocket)
        try:
            snapshot = await store.snapshot()
            await websocket.send_json(snapshot.to_dict())
            while True:
                await websocket.receive_text()
        except WebSocketDisconnect:
            await manager.disconnect(websocket)

    return app


def cli() -> None:
    settings = load_settings()
    app = create_app(token=settings.token)
    uvicorn.run(app, host=settings.host, port=settings.port)


app = create_app()

