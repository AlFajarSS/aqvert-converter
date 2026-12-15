# AQvert

🌐 **Bahasa:** **Indonesia** | [English](readme_english.md)

Website converter file open source dengan tampilan minimalis, mode gelap/terang, dan dua bahasa (Indonesia/Inggris).
Frontend memakai **React (Vite)**, backend memakai **Python (FastAPI)**. Konversi dikerjakan oleh Pillow, FFmpeg, PDFium, dan LibreOffice.

# AQvert

> **English summary:** AQvert is an open-source, self-hostable file converter (images, video, audio, GIF, PDF and documents).
> React (Vite) frontend, Python (FastAPI) backend. Uploaded files are processed temporarily and deleted automatically.
> Run it locally with Docker (`docker compose up --build`) or follow the steps below. MIT licensed (see [LICENSE](LICENSE) and [THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md)).

Website converter file open source dengan tampilan minimalis, mode gelap/terang, dan dua bahasa (Indonesia/Inggris).
Frontend memakai **React (Vite)**, backend memakai **Python (FastAPI)**. Konversi dikerjakan oleh Pillow, FFmpeg, PDFium, dan LibreOffice.

## Fitur

| Kategori | Fitur | Ukuran maks. |
|---|---|---|
| **Gambar** | Image Converter (PNG, JPG, WEBP, BMP, GIF, TIFF), PNG → SVG, WEBP → JPG, WEBP → PNG, JFIF → PNG, HEIC → JPG, HEIC → PNG, SVG Converter | 200 MB |
| **Video & Audio** | Video Converter, MP4 Converter, MOV → MP4, Video → MP3, MP4 → MP3, Audio Converter, MP3 Converter, MP3 → OGG | 1 GB |
| **GIF** | Video → GIF (pilihan lebar, fps, durasi), GIF → MP4, GIF → WEBP | 100–200 MB |
| **PDF & Dokumen** | PDF Converter (PDF → PNG/JPG/TXT, pilihan dpi dan jumlah halaman), Document Converter (DOCX, DOC, ODT, RTF, TXT ↔ PDF dan format dokumen lain) | 1 GB (PDF), 200 MB (dokumen) |

Beberapa file bisa diproses sekaligus. Setelah selesai, hasilnya diunduh lewat tombol Download.

## Kebutuhan

| Kebutuhan | Dipakai untuk | Wajib? |
|---|---|---|
| Python 3.10+ dan Node.js 18+ | menjalankan backend dan frontend | ya |
| **FFmpeg** | video, audio, GIF | untuk fitur video, audio, GIF |
| **LibreOffice** | Document Converter | hanya untuk Document Converter |
| **Cairo** | SVG Converter | hanya untuk SVG Converter |

Fitur yang programnya belum terpasang menampilkan pesan "belum siap di server", dan fitur lain tetap berjalan.

**Cara memasang program tambahan:**
- **Windows:** `winget install ffmpeg` (buka ulang terminal), pasang LibreOffice dari libreoffice.org, dan untuk SVG pasang GTK3 runtime for Windows. Jika `soffice.exe` tidak ada di folder bawaan, atur variabel lingkungan `AQVERT_SOFFICE` ke jalurnya.
- **macOS:** `brew install ffmpeg cairo` dan `brew install --cask libreoffice`.
- **Linux (Debian/Ubuntu):** `sudo apt install ffmpeg libcairo2 libreoffice-writer`.

## Cara menjalankan

### 1. Di browser lewat GitHub Codespaces
Klik **Code → Codespaces → Create codespace**. Tunggu instalasi selesai, lalu buka tab **Ports** dan klik alamat port 5173. Jika server belum berjalan, ketik `bash scripts/dev.sh`.

### 2. Dengan Docker
```bash
docker compose up --build
```
Buka http://localhost:8000 (frontend dan backend menjadi satu server). Agar hanya komputermu yang bisa mengakses, ubah `"8000:8000"` di `docker-compose.yml` menjadi `"127.0.0.1:8000:8000"`.

### 3. Tanpa Docker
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
npm run dev                     # buka http://localhost:5173
```
Setelah `npm run build` di folder `frontend`, backend juga menyajikan tampilannya sendiri, jadi cukup buka http://localhost:8000.

### Tes
```bash
cd backend
pip install -r requirements-dev.txt
python -m pytest -q
```
Tes yang butuh FFmpeg, LibreOffice, atau Cairo dilewati otomatis jika programnya tidak ada.

## Struktur proyek
```
├─ backend/
│  ├─ main.py                  # API: convert, download, bug-report
│  ├─ core/                    # config.py (batas & pengaturan), storage.py (file sementara)
│  ├─ converters/
│  │  ├─ base.py               # kelas Converter, Option, validasi gambar
│  │  ├─ __init__.py           # memuat SEMUA fitur otomatis (tidak perlu diedit)
│  │  ├─ shared/               # kode bersama: media.py (FFmpeg), office.py (LibreOffice), isolated.py (proses terpisah)
│  │  ├─ image/  video-and-audio/  gif/  pdf-and-documents/  others/     # SATU FILE = SATU FITUR
│  ├─ workers/                 # skrip yang dijalankan sebagai proses terpisah (pdf_worker.py)
│  └─ tests/
└─ frontend/
   ├─ public/theme-init.js     # menyetel tema sebelum halaman tergambar
   └─ src/                     # features.js, i18n.js, info.js, pages/, components/
```

## Menambah fitur baru
Contoh: `gif-to-png`.
1. **Backend:** taruh satu file di folder kategorinya, mis. `backend/converters/gif/gif_to_png.py`. Salin file fitur yang mirip, ubah isinya, pastikan ada variabel `CONVERTER`. File itu **otomatis terdaftar**, dan nama folder otomatis menjadi kategorinya.
2. **Tampilan:** tambahkan satu entri di `frontend/src/features.js` (`category` harus sama dengan nama folder, `maxMB` sama dengan batas di backend).
3. **Teks:** tambahkan `f_nama_fitur` dan `d_nama_fitur` di `frontend/src/i18n.js` (ID dan EN). Penjelasan di `info.js` bersifat opsional.
4. **Tes:** tambahkan di `backend/tests/`.

Kategori baru: buat folder baru di `backend/converters/`, lalu tambahkan namanya di `CATEGORIES` (`features.js`) dan teks `cat_nama_kategori` di `i18n.js`.

Batas tiap fitur diatur lewat `Converter(..., max_bytes=..., timeout=..., options=...)`. Bawaannya 200 MB dan 60 detik. Pilihan pengguna (dropdown) dideklarasikan dengan `Option(...)` dan harus sama dengan `options` di `features.js`.

## Pengaturan (variabel lingkungan)

| Variabel | Fungsi | Bawaan |
|---|---|---|
| `AQVERT_ORIGINS` | alamat frontend yang boleh memanggil API (dipisah koma) | `http://localhost:5173,http://127.0.0.1:5173` |
| `AQVERT_MAX_CONCURRENT` | jumlah konversi yang berjalan bersamaan | `2` |
| `AQVERT_TMP` | folder file sementara | `backend/tmp` |
| `AQVERT_FRONTEND_DIST` | folder hasil build frontend yang disajikan backend | `frontend/dist` |
| `AQVERT_SOFFICE` | jalur `soffice` (LibreOffice) jika tidak ditemukan otomatis | otomatis |
| `VITE_API_URL` | (frontend) alamat backend jika berbeda domain | kosong |
| `VITE_BASE` | (frontend) sub-folder untuk GitHub Pages, mis. `/nama-repo/` | `/` |

Batas lain ada di `backend/core/config.py`: rate limit 30 konversi per menit dan 5 laporan per jam per IP, serta file dihapus otomatis setelah 30 menit.

## Keamanan
Layanan yang menerima file dari orang lain selalu berisiko. Yang sudah dilakukan:
- Batas ukuran per fitur, diperiksa dari `Content-Length` dan lagi saat file disimpan.
- Validasi **isi** file, bukan hanya ekstensi. Gambar raksasa (lebih dari 100 juta piksel) dan halaman PDF raksasa ditolak atau dikecilkan.
- Nama file diganti acak, nama hasil disanitasi.
- File asli dihapus segera setelah convert. Hasil dihapus setelah diunduh atau setelah 30 menit. Folder sementara dibersihkan saat server start dan stop.
- FFmpeg dijalankan tanpa shell, format input dipaksa sesuai ekstensi, dan hanya boleh membaca file lokal.
- PDF dan LibreOffice dijalankan sebagai **proses terpisah** dengan batas waktu. Saat waktu habis, seluruh proses turunannya dimatikan, jadi PDF atau dokumen yang membuat pustaka crash tidak menjatuhkan server.
- Dokumen yang berisi makro, objek atau gambar tertaut ke luar, atau yang menyerupai zip bomb ditolak.
- Rate limit per IP, batas konversi bersamaan, CORS dibatasi, header keamanan, dan dokumentasi API dimatikan.

**Yang perlu kamu ingat:**
- Semua ini **mengurangi risiko, bukan menjaminnya**. LibreOffice dan FFmpeg tetap memproses file dari orang yang tidak dikenal. Untuk server publik, jalankan di Docker atau server terpisah, dan batasi akses jaringan keluarnya jika bisa.
- Laporan bug disimpan di `backend/data/reports.jsonl` (maks. 5 MB). Kolom kontak berisi data pribadi, jadi jangan masukkan file itu ke Git (sudah ada di `.gitignore`).
- Rate limit memakai IP koneksi langsung. Di belakang reverse proxy, semua pengguna terlihat sebagai satu IP, jadi atur dengan hati-hati sebelum membuka layanan untuk umum.

## Pemasangan di server
- Jalankan `npm run build`, sajikan lewat backend (satu server) atau lewat nginx dengan proxy `/api` ke backend.
- Di nginx, atur `client_max_body_size` sebesar fitur terbesar (mis. `1100m` untuk video, audio, dan PDF).
- Pakai HTTPS. Set `AQVERT_ORIGINS=https://domainmu.com` jika frontend dan backend berbeda domain.
- Server kecil tidak cocok untuk video besar. Turunkan `max_bytes` dan `timeout` fitur yang berat.
- GitHub Pages hanya bisa menyajikan frontend, jadi backend harus di-host terpisah (lihat komentar di `.github/workflows/deploy-pages.yml`).

## Melaporkan bug
Pakai halaman **Lapor Bug** di dalam aplikasi, atau buat issue di GitHub. Ganti `REPO_URL` di `frontend/src/config.js` dengan alamat repo kamu supaya tautannya benar.

## Lisensi
Kode AQvert berlisensi **MIT**, lihat [LICENSE](LICENSE).

Pustaka dan program yang dipakai memiliki lisensi sendiri, lihat [THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md). **Jika kamu membagikan image Docker atau paket siap pakai** (bukan hanya kode sumber ini), image itu berisi FFmpeg, LibreOffice, dan pustaka lain berlisensi GPL/LGPL/MPL yang punya kewajiban sendiri. Baca bagian "Kapan lisensi di atas berpengaruh" di file tersebut.
