# AQvert

🌐 **Language:** [Indonesia](README.md) | **English**

An open-source, self-hostable file converter with a minimalist UI, dark/light mode, and bilingual support (Indonesian/English).
The frontend is built with **React (Vite)**, and the backend runs on **Python (FastAPI)**. File conversions are powered by Pillow, FFmpeg, PDFium, and LibreOffice.

## Features

| Category | Features | Max Size |
|---|---|---|
| **Images** | Image Converter (PNG, JPG, WEBP, BMP, GIF, TIFF), PNG → SVG, WEBP → JPG, WEBP → PNG, JFIF → PNG, HEIC → JPG, HEIC → PNG, SVG Converter | 200 MB |
| **Video & Audio** | Video Converter, MP4 Converter, MOV → MP4, Video → MP3, MP4 → MP3, Audio Converter, MP3 Converter, MP3 → OGG | 1 GB |
| **GIF** | Video → GIF (custom width, fps, duration), GIF → MP4, GIF → WEBP | 100–200 MB |
| **PDF & Documents** | PDF Converter (PDF → PNG/JPG/TXT, custom DPI and page count), Document Converter (DOCX, DOC, ODT, RTF, TXT ↔ PDF and other document formats) | 1 GB (PDF), 200 MB (documents) |

Multiple files can be processed simultaneously. Once finished, results can be downloaded via the Download button.

## Requirements

| Requirement | Used For | Required? |
|---|---|---|
| Python 3.10+ and Node.js 18+ | Running the backend and frontend | Yes |
| **FFmpeg** | Video, audio, GIF | Required for video, audio, and GIF features |
| **LibreOffice** | Document Converter | Only for Document Converter |
| **Cairo** | SVG Converter | Only for SVG Converter |

Features whose underlying tools are not installed will display a "not ready on server" message, while all other features continue to work normally.

**How to install additional programs:**
- **Windows:** Run `winget install ffmpeg` (restart your terminal afterward), install LibreOffice from libreoffice.org, and install the GTK3 runtime for Windows for SVG support. If `soffice.exe` is not in the default directory, set the `AQVERT_SOFFICE` environment variable to its path.
- **macOS:** Run `brew install ffmpeg cairo` and `brew install --cask libreoffice`.
- **Linux (Debian/Ubuntu):** Run `sudo apt install ffmpeg libcairo2 libreoffice-writer`.

## How to Run

### 1. In the browser via GitHub Codespaces
Click **Code → Codespaces → Create codespace**. Wait for the setup to finish, then open the **Ports** tab and click the address for port 5173. If the server isn't running yet, type `bash scripts/dev.sh`.

### 2. With Docker
```bash
docker compose up --build
```
Open http://localhost:8000 (frontend and backend are served together). To restrict access to your local machine only, change `"8000:8000"` in `docker-compose.yml` to `"127.0.0.1:8000:8000"`.

### 3. Without Docker
```bash
# Terminal 1 - backend
cd backend
python -m venv .venv
.venv\Scripts\activate          # Windows. Mac/Linux: source .venv/bin/activate
pip install -r requirements.txt
uvicorn main:app --port 8000

# Terminal 2 - frontend
cd frontend
npm install
npm run dev                     # open http://localhost:5173
```
After running `npm run build` inside the `frontend` folder, the backend also serves the built frontend directly, so you only need to open http://localhost:8000.

### Tests
```bash
cd backend
pip install -r requirements-dev.txt
python -m pytest -q
```
Tests requiring FFmpeg, LibreOffice, or Cairo are automatically skipped if those programs are not installed.

## Project Structure
```
├─ backend/
│  ├─ main.py                  # API: convert, download, bug-report
│  ├─ core/                    # config.py (limits & settings), storage.py (temporary files)
│  ├─ converters/
│  │  ├─ base.py               # Converter class, Option, image validation
│  │  ├─ __init__.py           # automatically loads ALL features (no need to edit)
│  │  ├─ shared/               # shared modules: media.py (FFmpeg), office.py (LibreOffice), isolated.py (isolated processes)
│  │  ├─ image/  video-and-audio/  gif/  pdf-and-documents/  others/     # ONE FILE = ONE FEATURE
│  ├─ workers/                 # scripts run as separate processes (pdf_worker.py)
│  └─ tests/
└─ frontend/
   ├─ public/theme-init.js     # sets the theme before the page renders
   └─ src/                     # features.js, i18n.js, info.js, pages/, components/
```

## Adding a New Feature
Example: `gif-to-png`.
1. **Backend:** Place a single file inside its category folder, e.g., `backend/converters/gif/gif_to_png.py`. Copy a similar feature file, adjust its logic, and ensure the `CONVERTER` variable is defined. The file is **automatically registered**, and the folder name automatically becomes its category.
2. **Frontend:** Add an entry in `frontend/src/features.js` (`category` must match the folder name, and `maxMB` must match the backend limit).
3. **Localization:** Add `f_feature_name` and `d_feature_name` in `frontend/src/i18n.js` (ID and EN). Explanations in `info.js` are optional.
4. **Tests:** Add test cases in `backend/tests/`.

Adding a new category: create a new folder under `backend/converters/`, then add its name to `CATEGORIES` (`features.js`) and the `cat_category_name` label in `i18n.js`.

Per-feature limits are configured via `Converter(..., max_bytes=..., timeout=..., options=...)`. The defaults are 200 MB and 60 seconds. User options (dropdowns) are declared using `Option(...)` and must match `options` in `features.js`.

## Configuration (Environment Variables)

| Variable | Description | Default |
|---|---|---|
| `AQVERT_ORIGINS` | Allowed frontend origins for API calls (comma-separated) | `http://localhost:5173,http://127.0.0.1:5173` |
| `AQVERT_MAX_CONCURRENT` | Maximum number of concurrent conversions | `2` |
| `AQVERT_TMP` | Temporary files directory | `backend/tmp` |
| `AQVERT_FRONTEND_DIST` | Built frontend directory served by the backend | `frontend/dist` |
| `AQVERT_SOFFICE` | Path to `soffice` (LibreOffice) if not auto-detected | auto |
| `VITE_API_URL` | (Frontend) Backend URL if hosted on a different domain | empty |
| `VITE_BASE` | (Frontend) Sub-path for GitHub Pages, e.g., `/repo-name/` | `/` |

Additional limits are defined in `backend/core/config.py`: a rate limit of 30 conversions per minute and 5 bug reports per hour per IP, with automatic file deletion after 30 minutes.

## Security
Any service accepting user-uploaded files carries inherent risks. Here is what has been implemented:
- Per-feature file size limits, checked via `Content-Length` and enforced again while saving to disk.
- **Content** validation, not just file extensions. Oversized images (over 100 million pixels) and massive PDF pages are rejected or downscaled.
- Filenames are randomized, and output filenames are sanitized.
- Original files are deleted immediately after conversion. Output files are deleted upon download or after 30 minutes. Temporary folders are purged on server startup and shutdown.
- FFmpeg runs without a shell, input formats are strictly enforced based on extensions, and reading is restricted to local files only.
- PDF and LibreOffice jobs run in **isolated processes** with strict timeouts. When a timeout occurs, the entire child process tree is killed so malformed files that crash a library won't bring down the server.
- Documents containing macros, external linked objects/images, or zip-bomb characteristics are rejected.
- Per-IP rate limiting, concurrent conversion limits, restricted CORS, security headers, and disabled API documentation.

**Keep in mind:**
- These measures **reduce risk, not eliminate it**. LibreOffice and FFmpeg still parse files from untrusted sources. For public deployments, run the app inside Docker or an isolated server, and restrict outbound network access if possible.
- Bug reports are stored in `backend/data/reports.jsonl` (max 5 MB). The contact field contains personal data, so never commit this file to Git (already listed in `.gitignore`).
- Rate limiting relies on the direct connection IP. Behind a reverse proxy, all users may appear as a single IP, so configure proxy headers carefully before opening the service to the public.

## Server Deployment
- Run `npm run build`, then serve through the backend (single server) or via Nginx proxying `/api` to the backend.
- In Nginx, set `client_max_body_size` to match your largest feature limit (e.g., `1100m` for video, audio, and PDF).
- Use HTTPS. Set `AQVERT_ORIGINS=https://yourdomain.com` if the frontend and backend are on different domains.
- Small servers are not suitable for heavy video conversions. Lower `max_bytes` and `timeout` for resource-intensive features.
- GitHub Pages can only host the static frontend, so the backend must be hosted separately (see comments in `.github/workflows/deploy-pages.yml`).

## Reporting Bugs
Use the **Report Bug** page inside the app, or open an issue on GitHub. Update `REPO_URL` in `frontend/src/config.js` with your repository URL so the links point to the right place.

## License
AQvert's source code is licensed under the **MIT License**; see [LICENSE](LICENSE).

Third-party libraries and external programs carry their own licenses; see [THIRD_PARTY_NOTICES.en.md](THIRD_PARTY_NOTICES.en.md). **If you distribute pre-built Docker images or packaged binaries** (rather than just this source code), those bundles include FFmpeg, LibreOffice, and other libraries under GPL/LGPL/MPL licenses that carry specific obligations. Read the "When the Above Licenses Apply" section in that file.