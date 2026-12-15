/* DAFTAR FITUR (untuk tampilan).
   - category HARUS sama dengan nama folder di backend/converters/ (mis. "video-and-audio").
   - Entri tanpa category/maxMB dianggap gambar dengan batas 200 MB.
   - Menambah fitur: tambah satu entri di RAW, lalu teksnya di i18n.js (f_... dan d_...) dan penjelasan di info.js.
   - Fitur yang file converter-nya belum ada di backend: beri enabled: false (tampil "Segera hadir"). */
const RAW = [
  // ---------- image ----------
  { id: "image-converter", icon: "🖼️", enabled: true, label: "IMG → IMG",
    accept: ["png", "jpg", "jpeg", "jfif", "webp", "bmp", "gif", "tif", "tiff"],
    targets: ["png", "jpg", "webp", "bmp", "gif", "tiff"] },
  { id: "png-to-svg", icon: "✨", enabled: true, label: "PNG → SVG", accept: ["png"], targets: ["svg"] },
  { id: "webp-to-jpg", icon: "🌄", enabled: true, label: "WEBP → JPG", accept: ["webp"], targets: ["jpg"] },
  { id: "webp-to-png", icon: "🧩", enabled: true, label: "WEBP → PNG", accept: ["webp"], targets: ["png"] },
  { id: "jfif-to-png", icon: "📷", enabled: true, label: "JFIF → PNG", accept: ["jfif"], targets: ["png"] },
  { id: "heic-to-jpg", icon: "📱", enabled: true, label: "HEIC → JPG", accept: ["heic", "heif"], targets: ["jpg"] },
  { id: "heic-to-png", icon: "🍎", enabled: true, label: "HEIC → PNG", accept: ["heic", "heif"], targets: ["png"] },
  { id: "svg-converter", icon: "🎨", enabled: true, label: "SVG → IMG", accept: ["svg"], targets: ["png", "jpg", "webp"] },

  // ---------- video-and-audio ----------
  { id: "video-converter", icon: "🎬", enabled: true, category: "video-and-audio", maxMB: 1024, label: "VIDEO → VIDEO",
    accept: ["mp4", "mov", "mkv", "webm", "avi"], targets: ["mp4", "webm", "mkv", "mov"] },
  { id: "mp4-converter", icon: "📹", enabled: true, category: "video-and-audio", maxMB: 1024, label: "VIDEO → MP4",
    accept: ["mov", "mkv", "webm", "avi", "flv", "wmv", "m4v", "3gp"], targets: ["mp4"] },
  { id: "mov-to-mp4", icon: "🎞️", enabled: true, category: "video-and-audio", maxMB: 1024, label: "MOV → MP4",
    accept: ["mov"], targets: ["mp4"] },
  { id: "video-to-mp3", icon: "🎶", enabled: true, category: "video-and-audio", maxMB: 1024, label: "VIDEO → MP3",
    accept: ["mp4", "mov", "mkv", "webm", "avi", "flv", "wmv", "m4v", "3gp"], targets: ["mp3"] },
  { id: "mp4-to-mp3", icon: "🎵", enabled: true, category: "video-and-audio", maxMB: 1024, label: "MP4 → MP3",
    accept: ["mp4"], targets: ["mp3"] },
  { id: "audio-converter", icon: "🔊", enabled: true, category: "video-and-audio", maxMB: 1024, label: "AUDIO → AUDIO",
    accept: ["mp3", "wav", "ogg", "m4a", "aac", "flac", "opus"], targets: ["mp3", "wav", "ogg", "m4a", "flac"] },
  { id: "mp3-converter", icon: "🎼", enabled: true, category: "video-and-audio", maxMB: 1024, label: "AUDIO → MP3",
    accept: ["wav", "ogg", "m4a", "aac", "flac", "opus"], targets: ["mp3"] },
  { id: "mp3-to-ogg", icon: "🔄", enabled: true, category: "video-and-audio", maxMB: 1024, label: "MP3 → OGG",
    accept: ["mp3"], targets: ["ogg"] },

  // ---------- gif ----------
  { id: "video-to-gif", icon: "🎥", enabled: true, category: "gif", maxMB: 200, label: "VIDEO → GIF",
    accept: ["mp4", "mov", "mkv", "webm", "avi", "flv", "wmv", "m4v", "3gp"], targets: ["gif"],
    // pilihan pengguna; HARUS sama dengan GIF_OPTIONS di backend/converters/shared/media.py (unit: px | fps | s)
    options: [
      { name: "width", unit: "px", choices: [240, 320, 480, 640], default: 480 },
      { name: "fps", unit: "fps", choices: [5, 8, 10, 12, 15], default: 12 },
      { name: "duration", unit: "s", choices: [3, 5, 10, 15, 30], default: 10 },
    ] },
  { id: "gif-to-mp4", icon: "📼", enabled: true, category: "gif", maxMB: 100, label: "GIF → MP4", accept: ["gif"], targets: ["mp4"] },
  { id: "gif-to-webp", icon: "🌈", enabled: true, category: "gif", maxMB: 100, label: "GIF → WEBP", accept: ["gif"], targets: ["webp"] },

    // ---------- pdf-and-documents ----------
  { id: "pdf-converter", icon: "📄", enabled: true, category: "pdf-and-documents", maxMB: 1024, label: "PDF → IMG/TXT",
    accept: ["pdf"], targets: ["png", "jpg", "txt"],
    // HARUS sama dengan OPTIONS di backend/converters/pdf-and-documents/pdf_converter.py (unit: dpi | pages)
    options: [
      { name: "dpi", unit: "dpi", choices: [72, 100, 150, 200], default: 150 },
      { name: "pages", unit: "pages", choices: [1, 3, 5, 10, 25, 50], default: 10 },
    ] },
  { id: "document-converter", icon: "📝", enabled: true, category: "pdf-and-documents", maxMB: 200, label: "DOC → DOC",
    accept: ["docx", "doc", "odt", "rtf", "txt"], targets: ["pdf", "docx", "odt", "rtf", "txt"] },

  // ---------- others: tambahkan entri di sini nanti ----------
];

// Urutan kategori di menu & beranda (kategori tanpa fitur aktif otomatis disembunyikan)
export const CATEGORIES = ["image", "video-and-audio", "pdf-and-documents", "gif", "others"];

export const FEATURES = RAW.map((f) => ({ category: "image", maxMB: 200, ...f }));
