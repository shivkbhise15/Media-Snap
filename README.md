# MediaSnap

MediaSnap is a clean, modern web application for downloading publicly accessible **YouTube videos** and **Instagram Reels** in their original quality and audio.

## Features

- **Automatic Platform Detection:** Automatically identifies YouTube and Instagram URLs as you paste them.
- **Live Metadata Preview:** Displays thumbnail, title, duration, creator/channel, and platform badge before downloading.
- **Quality Selection:** Choose from supported resolutions (`360p`, `480p`, `720p`, `1080p`) while preserving original video & audio.
- **Real-Time Progress:** Tracks download and video/audio merging progress with speed and ETA.
- **Isolated & Temporary Storage:** Each download runs in an isolated temporary directory and is automatically cleaned up after streaming or TTL expiration.
- **Modern Dark UI:** Built with React, Vite, Tailwind CSS, and Lucide React icons.

## Tech Stack

- **Frontend:** React, Vite, Tailwind CSS, Lucide React
- **Backend:** Python, FastAPI, Uvicorn, yt-dlp, FFmpeg

## Project Structure

```text
download tool/
├── backend/
│   ├── app/
│   │   ├── main.py
│   │   ├── config.py
│   │   ├── models.py
│   │   ├── routers/
│   │   │   ├── common.py
│   │   │   ├── instagram.py
│   │   │   └── youtube.py
│   │   └── services/
│   │       ├── cleanup.py
│   │       ├── downloader.py
│   │       └── validators.py
│   ├── tests/
│   │   └── test_api.py
│   ├── .env.example
│   └── requirements.txt
├── frontend/
│   ├── index.html
│   ├── package.json
│   ├── postcss.config.js
│   ├── tailwind.config.js
│   ├── vite.config.js
│   ├── .env.example
│   └── src/
│       ├── App.jsx
│       ├── index.css
│       ├── main.jsx
│       ├── components/
│       │   ├── Header.jsx
│       │   ├── PlatformBadge.jsx
│       │   ├── ProgressBar.jsx
│       │   └── VideoPreviewCard.jsx
│       └── utils/
│           ├── api.js
│           └── urlDetector.js
├── .env.example
└── README.md
```

## Prerequisites

- **Python 3.10+**
- **Node.js 18+** & **npm**
- **FFmpeg** (recommended on `PATH` for merging high-resolution video and audio streams into MP4)

## Running Locally

### 1. Start the Backend (FastAPI)

```bash
cd backend
python -m venv .venv
```

Activate the virtual environment:
- **Windows (PowerShell):**
  ```powershell
  .\.venv\Scripts\Activate.ps1
  ```
- **macOS / Linux:**
  ```bash
  source .venv/bin/activate
  ```

Install dependencies and start Uvicorn:

```bash
pip install -r requirements.txt
cp .env.example .env   # Optional: customize settings
uvicorn app.main:app --reload --host 127.0.0.1 --port 8001
```

The backend API will be available at `http://127.0.0.1:8001` (health check: `GET /api/health`).

### 2. Start the Frontend (React + Vite)

Open a new terminal:

```bash
cd frontend
npm install
npm run dev
```

Open `http://localhost:5173` in your browser. The Vite dev server automatically proxies `/api/*` requests to `http://127.0.0.1:8001`.

### 3. Run Backend Tests

```bash
cd backend
.\.venv\Scripts\python.exe -m pytest -v
```

## API Endpoints

- `GET /api/health` — Service health check
- `POST /api/youtube/info` — Fetch YouTube video metadata
- `POST /api/youtube/download` — Start an isolated YouTube download job
- `GET /api/youtube/status/{job_id}` — Poll YouTube download progress
- `GET /api/youtube/file/{job_id}` — Stream the downloaded YouTube file
- `POST /api/instagram/info` — Fetch Instagram Reel metadata
- `POST /api/instagram/download` — Start an isolated Instagram Reel download job
- `GET /api/instagram/status/{job_id}` — Poll Instagram download progress
- `GET /api/instagram/file/{job_id}` — Stream the downloaded Instagram file

## Responsible Use

MediaSnap is intended strictly for downloading publicly accessible content that you own or have explicit permission to download. It does not bypass authentication, DRM, or private-content restrictions, and does not alter attribution or remove watermarks.
