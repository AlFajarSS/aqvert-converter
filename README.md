# AQvert

Website converter gambar open source. Frontend: React (Vite). Backend: Python (FastAPI + Pillow).

## Struktur
```
AQvert/
├─ backend/
│  ├─ main.py                  # API: convert, download, bug-report
│  ├─ core/config.py           # batas 200 MB, TTL, rate limit, CORS
│  ├─ core/storage.py          # file sementara & penghapusan otomatis
│  └─ converters/              # SATU FILE = SATU FITUR
│     ├─ __init__.py           # daftar fitur aktif (REGISTRY)
│     ├─ base.py               # validasi gambar & helper
│     ├─ image_converter.py
│     ├─ png_to_svg.py
│     ├─ webp_to_jpg.py
│     ├─ webp_to_png.py
│     └─ jfif_to_png.py
└─ frontend/src/
   ├─ features.js              # daftar fitur di UI (enabled true/false)
   ├─ i18n.js                  # teks Indonesia & Inggris
   ├─ pages/ (Home, Converter, Report)   └─ components/Navbar.jsx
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

## Menambah fitur baru (mis. heic-to-jpg)
1. Salin `backend/converters/webp_to_png.py` → `heic_to_jpg.py`, ubah isinya, pastikan ada `CONVERTER`.
2. Daftarkan di `backend/converters/__init__.py`.
3. Di `frontend/src/features.js` ubah `enabled: false` → `true`, lalu tambahkan penjelasan di `frontend/src/info.js`.

## Catatan pustaka
- **HEIC** memakai `pillow-heif` dan **SVG converter** memakai `cairosvg` (sudah ada di `requirements.txt`).
- Jika pustaka tidak terpasang, fitur itu menampilkan pesan "belum siap di server" dan fitur lain tetap jalan.
- **Windows:** `cairosvg` butuh library Cairo. Jika SVG converter menampilkan pesan itu, pasang GTK3 runtime for Windows lalu restart backend. Di Linux: `apt install libcairo2`. Di Mac: `brew install cairo`.

## Keamanan
- Batas 200 MB (disetel di `MAX_UPLOAD_BYTES` backend dan `MAX_BYTES` frontend; ubah keduanya bersamaan) (cek Content-Length + hitung saat menyimpan), gambar > 100 juta piksel ditolak.
- Validasi ekstensi **dan** isi file; nama file diganti UUID, nama hasil disanitasi.
- File asli dihapus segera setelah convert; hasil dihapus setelah diunduh atau 10 menit; folder sementara dibersihkan saat server start/stop.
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

## Lisensi
MIT License

Copyright (c) 2026 AlFajarSS

Permission is hereby granted, free of charge, to any person obtaining a copy
of this software and associated documentation files (the "Software"), to deal
in the Software without restriction, including without limitation the rights
to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
copies of the Software, and to permit persons to whom the Software is
furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in all
copies or substantial portions of the Software.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE
SOFTWARE.
