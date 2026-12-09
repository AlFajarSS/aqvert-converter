[English](./README.md) | [English Version](./README.eng.md) | [Bahasa Indonesia](./README.id.md)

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
