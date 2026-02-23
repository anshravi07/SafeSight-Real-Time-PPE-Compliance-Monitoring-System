"""
Snapshot Service — Saves violation frame captures.
"""
import cv2
import json
from datetime import datetime
from pathlib import Path
from backend.config import SNAPSHOTS_DIR


class SnapshotService:
    """Saves annotated frames when violations are detected."""

    def __init__(self):
        SNAPSHOTS_DIR.mkdir(parents=True, exist_ok=True)

    def save_snapshot(self, frame, violation_info: dict) -> str:
        """
        Save a violation frame as a JPEG image.

        Args:
            frame: OpenCV frame (numpy array)
            violation_info: Dict with violation details

        Returns:
            Path to saved snapshot
        """
        timestamp = datetime.utcnow().strftime("%Y%m%d_%H%M%S_%f")
        v_type = violation_info.get("violation_type", "violation")
        filename = f"{timestamp}_{v_type}.jpg"
        filepath = SNAPSHOTS_DIR / filename

        cv2.imwrite(str(filepath), frame, [cv2.IMWRITE_JPEG_QUALITY, 85])
        return str(filepath)

    def get_recent_snapshots(self, limit: int = 20) -> list:
        """Get the most recent snapshot file paths."""
        snapshots = sorted(
            SNAPSHOTS_DIR.glob("*.jpg"),
            key=lambda p: p.stat().st_mtime,
            reverse=True
        )
        return [str(s) for s in snapshots[:limit]]
