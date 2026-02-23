# 🔰 SafeSight — Real-Time PPE Compliance Monitoring System

A production-grade computer vision system that detects PPE (Personal Protective Equipment) compliance from live video streams and generates real-time alerts + analytics.

![Python](https://img.shields.io/badge/Python-3.10+-blue?logo=python)
![FastAPI](https://img.shields.io/badge/FastAPI-0.104+-green?logo=fastapi)
![React](https://img.shields.io/badge/React-18+-61DAFB?logo=react)
![YOLOv8](https://img.shields.io/badge/YOLOv8-Ultralytics-purple)

---

## 🏗 Architecture

```
Webcam / Video File
        ↓
YOLOv8 Model (PPE Detection)
        ↓
Compliance Logic Engine (IoU-based spatial reasoning)
        ↓
FastAPI Backend + WebSocket
        ↓
React Dashboard (Live Feed + Analytics + Alerts)
```

## 🔥 Key Features

- **Real-Time Detection** — YOLOv8-powered detection of persons, helmets, safety vests
- **Compliance Engine** — IoU-based spatial reasoning (not just class presence)
- **Live Dashboard** — React + Vite with glassmorphism dark theme
- **WebSocket Streaming** — Base64 MJPEG frames for browser-native rendering
- **Smart Alerts** — Cooldown-based violation alerting to prevent spam
- **Violation Snapshots** — Auto-saved annotated frames for each violation
- **Analytics** — Compliance trends, KPI cards, time-series charts
- **SQLite Database** — Persistent violation logs and detection statistics
- **Benchmarking** — CPU vs GPU performance comparison script

---

## 🛠 Tech Stack

| Layer | Technology |
|-------|-----------|
| Model | YOLOv8n (Ultralytics) + supervision |
| Backend | FastAPI + WebSocket + SQLAlchemy |
| Frontend | React 18 + Vite + Recharts |
| Database | SQLite (async via aiosqlite) |
| Vision | OpenCV + supervision |

---

## 🚀 Quick Start

### 1. Clone & Setup Backend

```bash
# Create virtual environment
python -m venv venv
venv\Scripts\activate        # Windows
# source venv/bin/activate   # Linux/Mac

# Install dependencies
pip install -r backend/requirements.txt

# Download YOLOv8 model
python scripts/download_model.py
```

### 2. Setup Frontend

```bash
cd frontend
npm install
cd ..
```

### 3. Run

**Terminal 1 — Backend:**
```bash
python -m uvicorn backend.main:app --host 0.0.0.0 --port 8000 --reload
```

**Terminal 2 — Frontend:**
```bash
cd frontend
npm run dev
```

Open **http://localhost:5173** → Click **"Start Detection"**

---

## 📊 API Endpoints

| Method | Endpoint | Description |
|--------|----------|-------------|
| POST | `/api/stream/start` | Start detection stream |
| POST | `/api/stream/stop` | Stop stream |
| GET | `/api/stream/status` | Stream status |
| GET | `/api/stats` | Detection statistics |
| GET | `/api/violations` | Violation log (paginated) |
| GET | `/api/violations/{id}/snapshot` | Violation snapshot image |
| POST | `/api/alerts/clear` | Clear all alerts |
| WS | `/ws/stream` | WebSocket live stream |

---

## 🧠 Compliance Logic

The system uses **spatial reasoning**, not just class detection:

1. For each detected `person`, extract **head region** (top 35%) and **torso region** (20-75%)
2. Check if any `helmet` bounding box overlaps with the head region (IoU threshold)
3. Check if any `vest` bounding box overlaps with the torso region
4. If either is missing → **VIOLATION** with categorization

This demonstrates **engineering thinking** — reasoning about spatial relationships.

---

## 📁 Project Structure

```
SafeSight/
├── backend/
│   ├── main.py             # FastAPI entry point
│   ├── config.py           # All configurable parameters
│   ├── models/
│   │   ├── detector.py     # YOLOv8 wrapper
│   │   └── compliance.py   # IoU-based compliance engine
│   ├── api/
│   │   ├── routes.py       # REST endpoints
│   │   └── websocket.py    # WebSocket stream manager
│   ├── services/
│   │   ├── alert_service.py    # Cooldown-based alerting
│   │   ├── snapshot_service.py # Frame capture
│   │   └── analytics.py       # Stats aggregation
│   └── database/
│       ├── db.py           # SQLAlchemy setup
│       └── models.py       # DB schema
├── frontend/
│   ├── src/
│   │   ├── App.jsx         # Main dashboard
│   │   ├── components/     # LiveFeed, Stats, Chart, etc.
│   │   └── hooks/          # WebSocket hook
│   └── ...
├── scripts/
│   ├── download_model.py   # Model setup
│   └── benchmark.py        # Performance benchmarking
├── snapshots/              # Auto-saved violation frames
└── models/                 # YOLO weights
```

---

## 🐳 Docker Deployment

```bash
docker-compose up --build
```

This starts both services:
- **Backend** → `http://localhost:8000`
- **Frontend** → `http://localhost:80`

The nginx reverse proxy handles API and WebSocket routing automatically.

---

## 🏋 Benchmarking

```bash
python scripts/benchmark.py
```

Compares inference speed across CPU/GPU at multiple resolutions.

---

## 📝 Resume Bullet Point

> Built a real-time PPE compliance detection system using YOLOv8 and OpenCV with IoU-based spatial reasoning engine, integrated with FastAPI/WebSocket backend and React analytics dashboard. Implemented smart alerting with cooldown logic, violation snapshots, and SQLite persistence for industrial safety monitoring.

---

## 🤝 Contributing

1. Fork the repository
2. Create your feature branch (`git checkout -b feature/amazing-feature`)
3. Commit your changes (`git commit -m 'Add amazing feature'`)
4. Push to the branch (`git push origin feature/amazing-feature`)
5. Open a Pull Request

---

## 📄 License

This project is licensed under the MIT License — see the [LICENSE](LICENSE) file for details.
