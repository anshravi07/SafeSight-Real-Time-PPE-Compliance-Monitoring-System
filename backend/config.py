"""
SafeSight Configuration
"""
import os
from pathlib import Path

# Base directories
BASE_DIR = Path(__file__).resolve().parent.parent
BACKEND_DIR = Path(__file__).resolve().parent
SNAPSHOTS_DIR = BASE_DIR / "snapshots"
MODELS_DIR = BASE_DIR / "models"
DB_DIR = BACKEND_DIR / "database"

# Ensure directories exist
SNAPSHOTS_DIR.mkdir(parents=True, exist_ok=True)
MODELS_DIR.mkdir(parents=True, exist_ok=True)

# Model settings
MODEL_PATH = MODELS_DIR / "yolov8n.pt"
CONFIDENCE_THRESHOLD = 0.35
IOU_THRESHOLD = 0.45

# PPE Class mappings (will be updated based on model)
PPE_CLASSES = {
    "person": 0,
    "helmet": 1,
    "vest": 2,
    "no-helmet": 3,
    "no-vest": 4,
}

# Compliance settings
HELMET_IOU_THRESHOLD = 0.05  # Minimum overlap for helmet-person association
VEST_IOU_THRESHOLD = 0.1     # Minimum overlap for vest-person association
HEAD_REGION_RATIO = 0.35     # Top 35% of person bbox = head region
TORSO_REGION_RATIO = (0.2, 0.75)  # 20%-75% of person bbox = torso region

# Alert settings
VIOLATION_COOLDOWN_SECONDS = 30  # Seconds before re-alerting same region
MAX_SNAPSHOT_AGE_HOURS = 24      # Auto-cleanup old snapshots

# Database
DATABASE_URL = f"sqlite+aiosqlite:///{DB_DIR / 'safesight.db'}"

# Video source
VIDEO_SOURCE = 0  # 0 = webcam, or path to video file
MAX_FPS = 30

# WebSocket
WS_FRAME_INTERVAL = 0.033  # ~30 FPS target

# Server
HOST = "0.0.0.0"
PORT = 8000
CORS_ORIGINS = ["http://localhost:5173", "http://localhost:3000", "http://127.0.0.1:5173"]
