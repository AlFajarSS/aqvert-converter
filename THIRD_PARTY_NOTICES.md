# Lisensi pihak ketiga

🌐 **Bahasa:** **Indonesia** | [English](third_party_notices_english.md)

Kode AQvert sendiri berlisensi **MIT** (lihat [LICENSE](LICENSE)). AQvert memakai pustaka dan program lain yang **tidak disertakan di repo ini**: semuanya dipasang terpisah lewat `pip`, `npm`, atau pengelola paket sistem, dan tetap berada di bawah lisensinya masing-masing.

Kode AQvert sendiri berlisensi **MIT** (lihat [LICENSE](LICENSE)). AQvert memakai pustaka dan program lain yang **tidak disertakan di repo ini**: semuanya dipasang terpisah lewat `pip`, `npm`, atau pengelola paket sistem, dan tetap berada di bawah lisensinya masing-masing.

Daftar ini disusun pada 14 Desember 2026. Lisensi dan versi bisa berubah, jadi jalankan perintah di bagian "Memeriksa ulang" sebelum merilis versi baru.

> Dokumen ini catatan teknis, bukan nasihat hukum. Jika kamu berencana membagikan AQvert dalam bentuk paket jadi atau menjalankannya sebagai layanan komersial, konsultasikan ke ahli hukum.

## Pustaka Python (`backend/requirements.txt`)

| Pustaka | Dipakai untuk | Lisensi |
|---|---|---|
| FastAPI | API | MIT |
| Uvicorn | server | BSD-3-Clause |
| python-multipart | menerima unggahan file | Apache-2.0 |
| Pillow | semua fitur gambar | MIT-CMU (HPND) |
| pillow-heif | HEIC ke JPG/PNG | kodenya BSD-3-Clause, **tetapi paket biner resminya membawa libheif dan libde265 (LGPL-3.0) serta x265 (GPL-2.0 atau lebih baru); menurut catatan pillow-heif, paket biner itu secara keseluruhan berlisensi GPLv2** |
| CairoSVG | SVG Converter | LGPL |
| vtracer | PNG ke SVG (opsional) | MIT atau Apache-2.0 |
| pypdfium2 | PDF Converter | BSD-3-Clause atau Apache-2.0 (membawa PDFium, BSD-3-Clause) |
| pytest, pypdf | hanya untuk tes (`requirements-dev.txt`) | MIT, BSD-3-Clause |

## Pustaka frontend (`frontend/package.json`)

| Pustaka | Lisensi |
|---|---|
| React, React DOM | MIT |
| Vite, @vitejs/plugin-react | MIT |

## Program yang dipanggil sebagai proses terpisah

| Program | Dipakai untuk | Lisensi |
|---|---|---|
| FFmpeg | video, audio, GIF | LGPL-2.1 atau lebih baru, atau GPL-2 atau lebih baru, **tergantung cara build-nya**. Build dari Debian/Ubuntu dan banyak paket Windows memakai opsi `--enable-gpl` (karena libx264), jadi berlisensi GPL |
| LibreOffice | Document Converter | MPL-2.0 (sebagian komponen berlisensi lain) |

AQvert hanya **menjalankan** program-program ini (tidak menautkannya ke dalam kode AQvert), sehingga kode AQvert tetap MIT.

## Kapan lisensi di atas berpengaruh

**Hanya membagikan kode sumber AQvert (repo ini).** Tidak ada pustaka di atas yang ikut terbawa. Setiap orang memasangnya sendiri, jadi kewajiban lisensinya ada pada mereka dan kode AQvert tetap MIT.

**Menjalankannya di komputer sendiri atau sebagai layanan online.** Kewajiban GPL/LGPL yang menyangkut "membagikan" biasanya tidak muncul karena kamu tidak membagikan salinan programnya. Tidak ada pustaka AGPL di proyek ini (PyMuPDF sengaja dihindari karena AGPL).

**Membagikan image Docker, installer, atau paket siap pakai.** Di sini kamu ikut membagikan FFmpeg, LibreOffice, pustaka HEIC, dan lainnya, jadi kewajiban lisensi mereka berlaku untukmu. Secara umum itu berarti:
- menyertakan teks lisensi dan pemberitahuan hak cipta tiap komponen,
- untuk komponen GPL/LGPL: menyediakan kode sumbernya atau penawaran tertulis untuk memberikannya.

Cara paling sederhana adalah **tidak menerbitkan image jadi**, cukup bagikan `Dockerfile` supaya tiap orang membangun image-nya sendiri. Jika tetap ingin menerbitkan image, minta saran hukum dulu.

**Soal HEIC.** AQvert hanya perlu *membaca* HEIC, tidak pernah menulisnya. Bagian GPL dalam paket pillow-heif (encoder x265) sebenarnya tidak terpakai. Ada varian yang hanya berisi decoder dan tanpa x265; jika kamu ingin menghindari GPL dari sisi ini, teliti varian itu (kualitas dan keamanannya belum dievaluasi di proyek ini).

## Memeriksa ulang

```bash
# Python (jalankan di virtual environment backend)
pip install pip-licenses
pip-licenses --format=markdown

# Frontend (di folder frontend)
npx license-checker --summary

# Pustaka yang dibawa paket pillow-heif
#   lihat berkas  <venv>/Lib/site-packages/pillow_heif-*.dist-info/licenses/LICENSES_bundled.txt   (Mac/Linux: lib/python3.x/site-packages/...)

# Apakah FFmpeg kamu build GPL?  Cari tulisan --enable-gpl
ffmpeg -version
```
