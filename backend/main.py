"""
SafeSight — FastAPI Main Application
Real-Time PPE Compliance Monitoring System
"""
import os
from contextlib import asynccontextmanager
from fastapi import FastAPI, WebSocket, WebSocketDisconnect
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from backend.config import CORS_ORIGINS, SNAPSHOTS_DIR
from backend.database.db import init_db
from backend.api.routes import router
from backend.api.websocket import stream_manager


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Application lifespan — startup and shutdown events."""
    print("=" * 60)
    print("  🔰 SafeSight — PPE Compliance Monitoring System")
    print("=" * 60)

    # Initialize database
    await init_db()

    # Ensure snapshots directory exists
    SNAPSHOTS_DIR.mkdir(parents=True, exist_ok=True)

    print("[SafeSight] System ready. Waiting for connections...")
    yield

    # Shutdown
    print("[SafeSight] Shutting down...")
    await stream_manager.stop_stream()


# Create FastAPI app
app = FastAPI(
    title="SafeSight API",
    description="Real-Time PPE Compliance Monitoring System",
    version="1.0.0",
    lifespan=lifespan,
)

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=CORS_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Mount snapshots directory for serving images
if SNAPSHOTS_DIR.exists():
    app.mount("/snapshots", StaticFiles(directory=str(SNAPSHOTS_DIR)), name="snapshots")

# Include REST routes
app.include_router(router)


@app.websocket("/ws/stream")
async def websocket_stream(websocket: WebSocket):
    """WebSocket endpoint for live video stream."""
    await stream_manager.connect(websocket)
    try:
        while True:
            # Keep connection alive, receive any client messages
            data = await websocket.receive_text()
            # Client can send control commands
            if data == "ping":
                await websocket.send_json({"type": "pong"})
    except WebSocketDisconnect:
        stream_manager.disconnect(websocket)
    except Exception:
        stream_manager.disconnect(websocket)


@app.get("/")
async def root():
    """Health check endpoint."""
    return {
        "service": "SafeSight",
        "version": "1.0.0",
        "status": "running",
        "streaming": stream_manager.is_streaming,
    }


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(
        "backend.main:app",
        host="0.0.0.0",
        port=8000,
        reload=True,
    )
