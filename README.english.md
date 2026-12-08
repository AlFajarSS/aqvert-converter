[English](./README.md) | [English Version](./README.english.md)

# AQvert

Open-source file converter website. Frontend: React (Vite). Backend: Python (FastAPI + Pillow + FFmpeg).

## Structure
```
AQvert/
├─ backend/
│  ├─ main.py                  # API: convert, download, bug-report
│  ├─ core/config.py           # TTL, rate limit, CORS
│  ├─ core/storage.py          # temporary files & automatic cleanup
│  └─ converters/
│     ├─ base.py               # Converter class + image validation
│     ├─ __init__.py           # loads ALL features automatically (no need to edit)
│     ├─ shared/               # shared code (media.py = FFmpeg for video & audio)
│     ├─ image/                # ONE FILE = ONE FEATURE
│     ├─ video-and-audio/
│     ├─ pdf-and-documents/    # (no features yet)
│     ├─ gif/                  # (no features yet)
│     └─ others/               # (no features yet)
└─ frontend/src/
   ├─ features.js              # list of features in UI (category, format, size limit)
   ├─ i18n.js                  # Indonesian & English text
   ├─ info.js                  # explanation below each feature
   └─ pages/ (Home, Converter, Report), components/ (Navbar, InfoSection)
```

## Quickest Start
**In browser (GitHub Codespaces):** click the green **Code → Codespaces → Create codespace** button. Wait for installation to finish, then open the **Ports** tab and click port 5173. Backend and frontend start automatically (if not, run `bash scripts/dev.sh`).

**With Docker:** `docker compose up --build`, then open http://localhost:8000 (frontend and backend served as a single server).

**Without Docker:** follow the section below.

## Running
Requires Python 3.10+ and Node 18+.
```bash
# Terminal 1 – backend
cd backend
python -m venv .venv && source .venv/bin/activate   # Windows: .venv\Scripts\activate
pip install -r requirements.txt
uvicorn main:app --port 8000

# Terminal 2 – frontend
cd frontend
npm install
npm run dev        # open http://localhost:5173
```

## Adding a New Feature
Example: `gif-to-png`.
1. **Backend:** put a single file inside its category folder, e.g., `backend/converters/gif/gif_to_png.py`. Copy a similar feature file, modify its contents, and make sure the `CONVERTER` variable is defined. That file is **registered automatically**, and the folder name automatically becomes its category.
2. **UI:** in `frontend/src/features.js`, add an entry (`category` must match the folder name, `maxMB` = file size limit).
3. **Text:** in `frontend/src/i18n.js`, add `f_feature_name` and `d_feature_name` (ID and EN). Explanations in `info.js` are optional.
4. **Tests:** add tests in `backend/tests/`, then run `python -m pytest -q`.

New category: create a new folder in `backend/converters/`, add its name to `CATEGORIES` (`features.js`), and add `cat_category_name` text in `i18n.js`.

Size and time limits are configured per feature via `Converter(..., max_bytes=..., timeout=...)`. Defaults are 200 MB and 60 seconds. Video and audio use 1 GB (see `converters/shared/media.py`).

## Library Notes
- **HEIC** uses `pillow-heif`, **SVG converter** uses `cairosvg`, and **video & audio** use **FFmpeg**.
- FFmpeg must be installed on the machine/server: Windows `winget install ffmpeg` (then reopen terminal), Mac `brew install ffmpeg`, Linux `sudo apt install ffmpeg`. Check with `ffmpeg -version`. Docker and CI install it automatically.
- If a library is not installed, that feature displays a message that it is "not ready on the server" while other features continue to work.
- **Windows:** `cairosvg` requires the Cairo library. If the SVG converter displays that message, install GTK3 runtime for Windows and restart the backend. On Linux: `apt install libcairo2`. On Mac: `brew install cairo`.

## Security
- Per-feature size limits (images 200 MB, video/audio 1 GB; checks Content-Length + counts while saving; update `max_bytes` in the backend and `maxMB` in `features.js` together), and images > 100 million pixels are rejected.
- Validates both file extension **and** file content; filenames are replaced with UUIDs, and output names are sanitized.
- Original files are deleted immediately after conversion; output files are deleted after download or after 30 minutes; temporary folders are cleaned up when the server starts/stops.
- Rate limiting per IP, concurrent conversion limit, restricted CORS, security headers, and API docs disabled.
- Bug reports are saved in `backend/data/reports.jsonl` (max 5 MB, 5 reports/hour/IP).

## Single Server (Without Dev Server)
After running `npm run build` in `frontend/`, the backend automatically serves the build output. Simply run `uvicorn main:app --port 8000` and open http://localhost:8000.

## GitHub Pages (Optional)
GitHub Pages only serves the frontend. The backend must be hosted separately. See the comments in `.github/workflows/deploy-pages.yml`.

## Production
- Set origin: `AQVERT_ORIGINS=https://yourdomain.com`. Run `npm run build`, serve `dist/` via nginx, and proxy `/api` to the backend.
- In nginx, set `client_max_body_size 210m;`. Use HTTPS. If behind a proxy, rate limiting uses the proxy IP unless you set `--proxy-headers`.
- PNG→SVG: without `vtracer`, output uses a simple pixel-vector fallback; with `vtracer`, output is true vector.
- Rate limiting uses the direct connection IP. If behind a reverse proxy, configure `proxy-headers` carefully (do not trust all addresses).
- Replace `REPO_URL` in `frontend/src/config.js` with your GitHub repository.