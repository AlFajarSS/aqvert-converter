# Kontribusi ke AQvert

Terima kasih sudah mau membantu! 🙌

## Alur singkat
1. Fork repo, buat branch: `git checkout -b fitur/nama-fitur`
2. Jalankan proyek (lihat `README.md`) dan buat perubahanmu.
3. Pastikan tes lolos: `cd backend && python -m pytest -q` dan `cd frontend && npm run build`.
4. Buat Pull Request dengan penjelasan singkat.

## Menambah fitur converter
Satu file = satu fitur. Ikuti langkah "Menambah fitur baru" di `README.md`, dan tambahkan tes di `backend/tests/`.

## Aturan keamanan (wajib)
- Anggap semua file upload **tidak tepercaya**: validasi isi file, bukan hanya ekstensi.
- Jangan menyimpan file pengguna lebih lama dari yang perlu; file asli harus dihapus setelah convert.
- Jangan menambah endpoint yang membaca path dari input pengguna.
- Laporan kerentanan sebaiknya lewat GitHub *Security Advisories* (bukan issue publik).
