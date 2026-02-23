"""
REST API Routes for SafeSight.
"""
import os
from fastapi import APIRouter, Depends, HTTPException, Query
from fastapi.responses import FileResponse
from sqlalchemy.ext.asyncio import AsyncSession
from backend.database.db import get_session
from backend.api.websocket import stream_manager
from backend.config import SNAPSHOTS_DIR
from pydantic import BaseModel
from typing import Optional

router = APIRouter(prefix="/api")


class StreamStartRequest(BaseModel):
    source: Optional[str] = None  # Path to video file, or None for webcam


@router.post("/stream/start")
async def start_stream(request: StreamStartRequest = None):
    """Start the detection stream."""
    source = None
    if request and request.source:
        source = request.source
        if not os.path.exists(source):
            raise HTTPException(status_code=400, detail=f"Video file not found: {source}")

    result = await stream_manager.start_stream(source=source)
    return result


@router.post("/stream/stop")
async def stop_stream():
    """Stop the detection stream."""
    result = await stream_manager.stop_stream()
    return result


@router.get("/stream/status")
async def stream_status():
    """Get current stream status."""
    return {
        "is_streaming": stream_manager.is_streaming,
        "connections": len(stream_manager.active_connections),
        "model_loaded": stream_manager.model_loaded,
    }


@router.get("/stats")
async def get_stats():
    """Get current detection statistics."""
    stats = stream_manager.analytics_service.get_stats()
    return stats


@router.get("/violations")
async def get_violations(
    limit: int = Query(default=50, ge=1, le=200),
    offset: int = Query(default=0, ge=0),
    session: AsyncSession = Depends(get_session),
):
    """Get paginated violation log."""
    violations = await stream_manager.analytics_service.get_violations_from_db(
        session, limit=limit, offset=offset
    )
    return {"violations": violations, "total": len(violations)}


@router.get("/violations/{violation_id}/snapshot")
async def get_violation_snapshot(violation_id: int, session: AsyncSession = Depends(get_session)):
    """Serve a violation snapshot image."""
    from sqlalchemy import select
    from backend.database.models import Violation

    result = await session.execute(
        select(Violation).where(Violation.id == violation_id)
    )
    violation = result.scalar_one_or_none()

    if not violation or not violation.snapshot_path:
        raise HTTPException(status_code=404, detail="Snapshot not found")

    if not os.path.exists(violation.snapshot_path):
        raise HTTPException(status_code=404, detail="Snapshot file missing")

    return FileResponse(violation.snapshot_path, media_type="image/jpeg")


@router.get("/snapshots/recent")
async def get_recent_snapshots():
    """Get list of recent snapshot filenames."""
    snapshots = stream_manager.snapshot_service.get_recent_snapshots(limit=20)
    return {
        "snapshots": [
            {"filename": os.path.basename(s), "path": s}
            for s in snapshots
        ]
    }


@router.post("/alerts/clear")
async def clear_alerts():
    """Clear all active alerts."""
    stream_manager.alert_service.clear_alerts()
    return {"status": "cleared"}


@router.post("/stats/reset")
async def reset_stats():
    """Reset running statistics."""
    stream_manager.analytics_service.reset()
    return {"status": "reset"}
