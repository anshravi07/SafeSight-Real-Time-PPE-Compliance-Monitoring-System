"""
WebSocket handler for real-time video streaming and detection.
"""
import cv2
import json
import time
import base64
import asyncio
import numpy as np
from datetime import datetime
from fastapi import WebSocket, WebSocketDisconnect
from backend.models.detector import PPEDetector
from backend.models.compliance import ComplianceEngine
from backend.services.alert_service import AlertService
from backend.services.snapshot_service import SnapshotService
from backend.services.analytics import AnalyticsService
from backend.database.db import async_session
from backend.database.models import Violation
from backend.config import VIDEO_SOURCE, WS_FRAME_INTERVAL


class StreamManager:
    """Manages the video stream, detection pipeline, and WebSocket connections."""

    def __init__(self):
        self.detector = PPEDetector()
        self.compliance_engine = ComplianceEngine()
        self.alert_service = AlertService()
        self.snapshot_service = SnapshotService()
        self.analytics_service = AnalyticsService()
        self.active_connections: list[WebSocket] = []
        self.is_streaming = False
        self._stream_task = None
        self.video_source = VIDEO_SOURCE
        self.model_loaded = False

    def load_model(self):
        """Load the detection model."""
        if not self.model_loaded:
            self.detector.load()
            self.model_loaded = True

    async def connect(self, websocket: WebSocket):
        """Accept a new WebSocket connection."""
        await websocket.accept()
        self.active_connections.append(websocket)

    def disconnect(self, websocket: WebSocket):
        """Remove a WebSocket connection."""
        if websocket in self.active_connections:
            self.active_connections.remove(websocket)

    async def broadcast(self, message: dict):
        """Send a message to all connected clients."""
        disconnected = []
        for conn in self.active_connections:
            try:
                await conn.send_json(message)
            except Exception:
                disconnected.append(conn)
        for conn in disconnected:
            self.disconnect(conn)

    async def start_stream(self, source=None):
        """Start the video capture and detection loop."""
        if self.is_streaming:
            return {"status": "already_streaming"}

        if source is not None:
            self.video_source = source

        self.load_model()
        self.is_streaming = True
        self._stream_task = asyncio.create_task(self._detection_loop())
        return {"status": "started"}

    async def stop_stream(self):
        """Stop the video capture."""
        self.is_streaming = False
        if self._stream_task:
            self._stream_task.cancel()
            try:
                await self._stream_task
            except asyncio.CancelledError:
                pass
        return {"status": "stopped"}

    async def _detection_loop(self):
        """Main detection loop — captures frames, runs detection, sends results."""
        cap = cv2.VideoCapture(self.video_source)

        if not cap.isOpened():
            await self.broadcast({
                "type": "error",
                "message": f"Could not open video source: {self.video_source}"
            })
            self.is_streaming = False
            return

        frame_count = 0
        fps_start_time = time.time()
        fps = 0
        stat_save_counter = 0

        try:
            while self.is_streaming:
                ret, frame = cap.read()
                if not ret:
                    # If video file, loop back to start
                    if isinstance(self.video_source, str):
                        cap.set(cv2.CAP_PROP_POS_FRAMES, 0)
                        continue
                    else:
                        break

                # Run detection
                detection_result = self.detector.detect(frame)

                # Run compliance check
                compliance_results = self.compliance_engine.check_compliance(
                    persons=detection_result["persons"],
                    helmets=detection_result["helmets"],
                    vests=detection_result["vests"],
                    no_helmets=detection_result["no_helmets"],
                    no_vests=detection_result["no_vests"],
                )

                # Get summary
                summary = self.compliance_engine.get_summary(compliance_results)

                # Update analytics
                self.analytics_service.update_stats(summary)

                # Check for new alerts
                new_alerts = self.alert_service.check_and_alert(compliance_results)

                # Save snapshots for new violations
                for alert in new_alerts:
                    annotated_for_snap = self.detector.annotate_frame(
                        frame, detection_result["detections"], compliance_results
                    )
                    snapshot_path = self.snapshot_service.save_snapshot(
                        annotated_for_snap, alert
                    )

                    # Save to database
                    try:
                        async with async_session() as session:
                            violation = Violation(
                                violation_type=alert["violation_type"],
                                person_bbox=json.dumps(alert["person_bbox"]),
                                snapshot_path=snapshot_path,
                                missing_items=",".join(alert["missing_items"]),
                            )
                            session.add(violation)
                            await session.commit()
                    except Exception as e:
                        print(f"[SafeSight] DB error: {e}")

                # Annotate frame
                annotated = self.detector.annotate_frame(
                    frame, detection_result["detections"], compliance_results
                )

                # Calculate FPS
                frame_count += 1
                elapsed = time.time() - fps_start_time
                if elapsed > 1.0:
                    fps = frame_count / elapsed
                    frame_count = 0
                    fps_start_time = time.time()

                # Draw FPS
                cv2.putText(
                    annotated, f"FPS: {fps:.1f}", (10, 30),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.8, (0, 255, 255), 2
                )

                # Encode frame to base64
                _, buffer = cv2.imencode('.jpg', annotated, [cv2.IMWRITE_JPEG_QUALITY, 70])
                frame_b64 = base64.b64encode(buffer).decode('utf-8')

                # Broadcast to all clients
                message = {
                    "type": "frame",
                    "frame": frame_b64,
                    "stats": summary,
                    "alerts": [
                        {
                            "timestamp": a["timestamp"],
                            "violation_type": a["violation_type"],
                            "missing_items": a["missing_items"],
                        }
                        for a in new_alerts
                    ],
                    "fps": round(fps, 1),
                }

                await self.broadcast(message)

                # Periodically save stats to DB
                stat_save_counter += 1
                if stat_save_counter >= 150:  # ~every 5 seconds at 30fps
                    stat_save_counter = 0
                    try:
                        async with async_session() as session:
                            await self.analytics_service.save_stat_snapshot(session, summary)
                    except Exception as e:
                        print(f"[SafeSight] Stats DB error: {e}")

                # Frame rate control
                await asyncio.sleep(WS_FRAME_INTERVAL)

        except asyncio.CancelledError:
            pass
        except Exception as e:
            print(f"[SafeSight] Stream error: {e}")
            await self.broadcast({"type": "error", "message": str(e)})
        finally:
            cap.release()
            self.is_streaming = False


# Global stream manager instance
stream_manager = StreamManager()
