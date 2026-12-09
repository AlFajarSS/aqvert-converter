[English](#english) • [Bahasa Indonesia](#bahasa-indonesia)

---

# English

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

---

# Bahasa Indonesia

# AQvert

Website converter file open source. Frontend: React (Vite). Backend: Python (FastAPI + Pillow + FFmpeg).

## Struktur
```
AQvert/
├─ backend/
│  ├─ main.py                  # API: convert, download, bug-report
│  ├─ core/config.py           # TTL, rate limit, CORS
│  ├─ core/storage.py          # file sementara & penghapusan otomatis
│  └─ converters/
│     ├─ base.py               # kelas Converter + validasi gambar
│     ├─ __init__.py           # memuat SEMUA fitur otomatis (tidak perlu diedit)
│     ├─ shared/               # kode bersama (media.py = FFmpeg untuk video & audio)
│     ├─ image/                # SATU FILE = SATU FITUR
│     ├─ video-and-audio/
│     ├─ pdf-and-documents/    # (belum ada fitur)
│     ├─ gif/                  # (belum ada fitur)
│     └─ others/               # (belum ada fitur)
└─ frontend/src/
   ├─ features.js              # daftar fitur di tampilan (kategori, format, batas ukuran)
   ├─ i18n.js                  # teks Indonesia & Inggris
   ├─ info.js                  # penjelasan di bawah tiap fitur
   └─ pages/ (Home, Converter, Report), components/ (Navbar, InfoSection)
```

## Cara tercepat
**Di browser (GitHub Codespaces):** klik tombol hijau **Code → Codespaces → Create codespace**. Tunggu instalasi selesai, lalu buka tab **Ports** dan klik alamat port 5173. Backend dan frontend berjalan otomatis (jika belum, jalankan `bash scripts/dev.sh`).

**Dengan Docker:** `docker compose up --build`, lalu buka http://localhost:8000 (frontend dan backend jadi satu server).

**Tanpa Docker:** ikuti bagian berikut.

## Menjalankan
Butuh Python 3.10+ dan Node 18+.
```bash
# Terminal 1 – backend
cd backend
python -m venv .venv && source .venv/bin/activate   # Windows: .venv\Scripts\activate
pip install -r requirements.txt
uvicorn main:app --port 8000

# Terminal 2 – frontend
cd frontend
npm install
npm run dev        # buka http://localhost:5173
```

## Menambah fitur baru
Contoh: `gif-to-png`.
1. **Backend:** taruh satu file di folder kategorinya, mis. `backend/converters/gif/gif_to_png.py`. Salin file fitur yang mirip, ubah isinya, pastikan ada variabel `CONVERTER`. File itu **otomatis terdaftar**, dan nama folder otomatis menjadi kategorinya.
2. **Tampilan:** di `frontend/src/features.js` tambahkan satu entri (`category` harus sama dengan nama folder, `maxMB` = batas ukuran file).
3. **Teks:** di `frontend/src/i18n.js` tambahkan `f_nama_fitur` dan `d_nama_fitur` (ID dan EN). Penjelasan di `info.js` bersifat opsional.
4. **Tes:** tambahkan di `backend/tests/`, lalu jalankan `python -m pytest -q`.

Kategori baru: buat folder baru di `backend/converters/`, tambahkan namanya di `CATEGORIES` (`features.js`) dan teks `cat_nama_kategori` di `i18n.js`.

Batas ukuran dan waktu diatur per fitur lewat `Converter(..., max_bytes=..., timeout=...)`. Bawaannya 200 MB dan 60 detik. Video dan audio memakai 1 GB (lihat `converters/shared/media.py`).

## Catatan pustaka
- **HEIC** memakai `pillow-heif`, **SVG converter** memakai `cairosvg`, dan **video & audio** memakai **FFmpeg**.
- FFmpeg harus terpasang di komputer/server: Windows `winget install ffmpeg` (lalu buka ulang terminal), Mac `brew install ffmpeg`, Linux `sudo apt install ffmpeg`. Cek dengan `ffmpeg -version`. Docker dan CI sudah memasangnya otomatis.
- Jika pustaka tidak terpasang, fitur itu menampilkan pesan "belum siap di server" dan fitur lain tetap jalan.
- **Windows:** `cairosvg` butuh library Cairo. Jika SVG converter menampilkan pesan itu, pasang GTK3 runtime for Windows lalu restart backend. Di Linux: `apt install libcairo2`. Di Mac: `brew install cairo`.

## Keamanan
- Batas ukuran per fitur (gambar 200 MB, video/audio 1 GB; cek Content-Length + hitung saat menyimpan; ubah `max_bytes` di backend dan `maxMB` di `features.js` bersamaan), gambar > 100 juta piksel ditolak.
- Validasi ekstensi **dan** isi file; nama file diganti UUID, nama hasil disanitasi.
- File asli dihapus segera setelah convert; hasil dihapus setelah diunduh atau 30 menit; folder sementara dibersihkan saat server start/stop.
- Rate limit per IP, batas konversi bersamaan, CORS dibatasi, header keamanan, dokumentasi API dimatikan.
- Laporan bug disimpan di `backend/data/reports.jsonl` (maks 5 MB, 5 laporan/jam/IP).

## Satu server (tanpa dev server)
Setelah `npm run build` di `frontend/`, backend otomatis menyajikan hasil build itu. Cukup jalankan `uvicorn main:app --port 8000` dan buka http://localhost:8000.

## GitHub Pages (opsional)
GitHub Pages hanya menyajikan frontend. Backend harus di-host terpisah. Lihat komentar di `.github/workflows/deploy-pages.yml`.

## Produksi
- Set origin: `AQVERT_ORIGINS=https://domainmu.com`. Jalankan `npm run build`, sajikan `dist/` lewat nginx dan proxy `/api` ke backend.
- Di nginx set `client_max_body_size 210m;`. Pakai HTTPS. Jika di belakang proxy, rate limit memakai IP proxy kecuali kamu atur `--proxy-headers`.
- PNG→SVG: tanpa `vtracer` hasil memakai fallback pixel-vector sederhana; dengan `vtracer` hasilnya vektor sungguhan.
- Rate limit memakai IP koneksi langsung. Jika di belakang reverse proxy, atur proxy-headers dengan hati-hati (jangan percaya semua alamat).
- Ganti `REPO_URL` di `frontend/src/config.js` dengan repo GitHub kamu.
