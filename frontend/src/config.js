export const API = import.meta.env.VITE_API_URL || "";            // kosong = pakai proxy/satu domain
export const REPO_URL = "https://github.com/USERNAME/aqvert";     // GANTI dengan repo kamu
export const FILE_TTL_MIN = 30;   // lama file hasil disimpan sebelum dihapus otomatis (sama dengan FILE_TTL_SECONDS di backend/core/config.py)
// // Batas ukuran file sekarang per fitur: lihat maxMB di features.js dan max_bytes di backend/converters
